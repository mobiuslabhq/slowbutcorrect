"""p19 DUT variants (wake-up latency of a stream stage that powers down when idle)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input i_valid, output i_ready, input [31:0] i_data,
  output o_valid, input o_ready, output [31:0] o_data);
"""
def stage(T, W, ready="1'b1", extra=""):
    """sleeps after T idle cycles; a wake-up takes W cycles of i_valid; W may depend on the idle length"""
    return extra + f"""  reg v, asleep; reg [31:0] d; reg [8:0] idle; reg [3:0] wk, wl;
  assign i_ready = !asleep && (!v || o_ready) && ({ready}), o_valid = v, o_data = d;
  wire hs = i_valid && i_ready;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin v <= 0; asleep <= 0; idle <= 0; wk <= 0; wl <= 1; end
    else begin
      if (hs) begin v <= 1; d <= i_data; end else if (o_ready) v <= 0;
      if (i_valid || v) idle <= 0; else if (idle != 511) idle <= idle + 1;
      if (!asleep && !i_valid && !v && idle >= {T - 1}) asleep <= 1;
      if (asleep && !i_valid) wl <= {W};
      if (asleep && i_valid) begin if (wk + 1 >= wl) begin asleep <= 0; wk <= 0; end else wk <= wk + 1; end
    end
"""
V = {
  "good_nosleep": stage(10**6 % 511 + 1000, "1"),  # idle never reaches the threshold
  "good_fast": stage(8, "1"),
  "good_wake2": stage(4, "2"),
  "bad_deepsleep": stage(8, "idle >= 200 ? 6 : 1"),
  "bad_slowwake": stage(16, "4"),
  "bad_eager": stage(1, "3"),
  # after each wake-up, the next 8 beats come at half rate
  "bad_rewarm": stage(8, "1", "!(rw != 0 && tg)", """  reg [3:0] rw; reg tg;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin rw <= 0; tg <= 0; end
    else begin tg <= !tg; if (asleep) rw <= 8; else if (i_valid && i_ready && rw != 0) rw <= rw - 1; end
"""),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
