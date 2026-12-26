"""p20 DUT variants (write response latency, single-beat writes)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input aw_valid, output aw_ready, input [15:0] aw_addr,
  input w_valid, output w_ready, input [31:0] w_data,
  output b_valid, input b_ready);
"""
def core(extra_dly, extra="", block="1'b1"):
    """a write completes when both its AW and W have arrived; its B is due extra_dly cycles later (in order)"""
    return extra + f"""  reg [15:0] now; reg [15:0] due [0:15]; reg [4:0] bw, br, na, nw; wire [4:0] nb = bw - br;
  wire aw_hs = aw_valid && aw_ready, w_hs = w_valid && w_ready;
  wire pair = (na != 0 || aw_hs) && (nw != 0 || w_hs);
  assign aw_ready = na < 8 && nb < 15, w_ready = nw < 8 && nb < 15;
  assign b_valid = nb != 0 && now >= due[br[3:0]] && ({block});
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin now <= 0; bw <= 0; br <= 0; na <= 0; nw <= 0; end
    else begin
      now <= now + 1; na <= na + aw_hs - pair; nw <= nw + w_hs - pair;
      if (pair) begin due[bw[3:0]] <= now + 1 + ({extra_dly}); bw <= bw + 1; end
      if (b_valid && b_ready) br <= br + 1;
    end
"""
V = {
  "good_lat1": core("0"), "good_lat2": core("1"),
  "good_mixed": core("(aw_hs && w_hs) ? 1 : 0"),
  "bad_w_first": core("(na == 0 && nw != 0) ? 4 : 0"),
  "bad_same_cycle": core("(na == 0 && nw == 0) ? 3 : 0"),
  # 32 slow cycles after any B back-pressure
  "bad_after_bstall": core("slow != 0 ? 3 : 0", """  reg [5:0] slow;
  always @(posedge clk or negedge rst_n) if (!rst_n) slow <= 0; else if (!b_ready) slow <= 32; else if (slow != 0) slow <= slow - 1;
"""),
  # responses sent in pairs; a lone response waits up to 8 cycles for a partner
  "bad_coalesce": core("0", "", "nb >= 2 || now >= due[br[3:0]] + 7"),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
