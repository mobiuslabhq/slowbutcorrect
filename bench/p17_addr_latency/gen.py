"""p17 DUT variants (read latency for every address)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input ar_valid, output ar_ready, input [15:0] ar_addr,
  output r_valid, input r_ready, output [31:0] r_data);
  function [31:0] mem(input [15:0] a); mem = {a, ~a}; endfunction
"""
def slow(cond, k, extra=""):  # one-entry stage; a read meeting `cond` waits k extra cycles
    return extra + f"""  reg v; reg [15:0] a; reg [3:0] wt;
  assign r_valid = v && wt == 0, r_data = mem(a), ar_ready = !v || (wt == 0 && r_ready);
  wire hs = ar_valid && ar_ready;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) v <= 0;
    else if (hs) begin v <= 1; a <= ar_addr; wt <= ({cond}) ? {k} : 0; end
    else if (v && wt != 0) wt <= wt - 1;
    else if (r_ready) v <= 0;
"""
PIPE2 = """  reg v0, v1; reg [15:0] a0, a1; wire adv = !v1 || r_ready;
  assign ar_ready = adv, r_valid = v1, r_data = mem(a1);
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin v0 <= 0; v1 <= 0; end
    else if (adv) begin v1 <= v0; a1 <= a0; v0 <= ar_valid; a0 <= ar_addr; end
"""
FIFO = """  reg [15:0] q [0:3]; reg [2:0] w, r; wire [2:0] n = w - r;
  assign ar_ready = n != 4, r_valid = n != 0, r_data = mem(q[r[1:0]]);
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin w <= 0; r <= 0; end
    else begin
      if (ar_valid && ar_ready) begin q[w[1:0]] <= ar_addr; w <= w + 1; end
      if (r_valid && r_ready) r <= r + 1;
    end
"""
LAST = """  reg [15:0] last;
  always @(posedge clk or negedge rst_n) if (!rst_n) last <= 0; else if (ar_valid && ar_ready) last <= ar_addr;
"""
V = {
  "good_stage": slow("1'b0", 0), "good_pipe2": PIPE2, "good_fifo4": FIFO,
  "bad_page": slow("ar_addr[15:10] != last[15:10]", 3, LAST),
  "bad_region": slow("ar_addr >= 16'hF000", 4),
  "bad_bank": slow("ar_addr[3:2] == last[3:2]", 2, LAST),
  "bad_unaligned": slow("ar_addr[1:0] != 0", 2),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
