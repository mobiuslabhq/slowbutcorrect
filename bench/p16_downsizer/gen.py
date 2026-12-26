"""p16 DUT variants (64-to-32 stream downsizer throughput)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input i_valid, output i_ready, input [63:0] i_data, input i_last,
  output o_valid, input o_ready, output [31:0] o_data, output o_last);
"""
def reg(ready, extra="", block="1'b0"):  # one 64-bit holding register, `h` selects the half being sent
    return extra + f"""  reg v, h, l; reg [63:0] d;
  wire blk = {block};
  assign o_valid = v && !blk, o_data = h ? d[63:32] : d[31:0], o_last = h && l, i_ready = {ready};
  wire ohs = o_valid && o_ready;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin v <= 0; h <= 0; end
    else if (i_valid && i_ready) begin v <= 1; h <= 0; d <= i_data; l <= i_last; end
    else if (ohs) begin if (h) v <= 0; h <= !h; end
"""
GOOD_REG = reg("!v || (h && o_ready && !blk)")
def fifo(depth, bits):
    return f"""  reg [64:0] q [0:{depth - 1}]; reg [{bits}:0] w, r; reg h; wire [{bits}:0] n = w - r;
  wire [64:0] t = q[r[{bits - 1}:0]];
  assign i_ready = n != {depth}, o_valid = n != 0, o_data = h ? t[64:33] : t[32:1], o_last = h && t[0];
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin w <= 0; r <= 0; h <= 0; end
    else begin
      if (i_valid && i_ready) begin q[w[{bits - 1}:0]] <= {{i_data, i_last}}; w <= w + 1; end
      if (o_valid && o_ready) begin h <= !h; if (h) r <= r + 1; end
    end
"""
V = {
  "good_reg": GOOD_REG, "good_fifo2": fifo(2, 1), "good_fifo4": fifo(4, 2),
  "bad_gap": reg("!v"),
  "bad_after_last": reg("!v || (h && o_ready && !blk)", "  reg gap;\n", "gap") +
    "  always @(posedge clk or negedge rst_n) if (!rst_n) gap <= 0; else gap <= ohs && o_last;\n",
  "bad_every64": reg("!v || (h && o_ready && !blk)", "  reg [6:0] c;\n", "c == 64") +
    "  always @(posedge clk or negedge rst_n) if (!rst_n) c <= 0; else if (c == 64) c <= 0; else if (ohs) c <= c + 1;\n",
  # after any sink stall, a bubble after every beat until the source goes idle
  "bad_after_stall": reg("!v || (h && o_ready && !blk)", "  reg slow, gap;\n", "slow && gap") + """  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin slow <= 0; gap <= 0; end
    else begin gap <= ohs; if (!i_valid) slow <= 0; else if (!o_ready) slow <= 1; end
""",
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
