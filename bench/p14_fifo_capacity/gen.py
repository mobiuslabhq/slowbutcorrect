"""p14 DUT variants (stream buffer capacity and recovery)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input i_valid, output i_ready, input [31:0] i_data,
  output o_valid, input o_ready, output [31:0] o_data);
"""
def fifo(depth, bits, ready, extra=""):
    return f"""  reg [31:0] q [0:{depth - 1}]; reg [{bits}:0] w, r; wire [{bits}:0] n = w - r;
  assign o_valid = n != 0, o_data = q[r[{bits - 1}:0]], i_ready = {ready};
{extra}  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin w <= 0; r <= 0; end
    else begin
      if (i_valid && i_ready) begin q[w[{bits - 1}:0]] <= i_data; w <= w + 1; end
      if (o_valid && o_ready) r <= r + 1;
    end
"""
SKID = """module dut_skid(input clk, input rst_n, input iv, output ir, input [31:0] id, output ov, input orr, output [31:0] od);
  reg v, sv; reg [31:0] d, sd;
  assign ir = !sv, ov = v, od = d;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin v <= 0; sv <= 0; end
    else if (!v || orr) begin
      if (sv) begin d <= sd; v <= 1; sv <= 0; end
      else begin v <= iv; d <= id; end
    end else if (iv && ir) begin sd <= id; sv <= 1; end
endmodule
"""
CHAIN = """  wire mv, mr; wire [31:0] md;
  dut_skid a(clk, rst_n, i_valid, i_ready, i_data, mv, mr, md);
  dut_skid b(clk, rst_n, mv, mr, md, o_valid, o_ready, o_data);
"""
V = {
  "good_fifo4": fifo(4, 2, "n != 4"),
  "good_fifo8": fifo(8, 3, "n != 8"),
  "good_skid2x": CHAIN,
  "bad_depth3": fifo(4, 2, "n < 3"),
  "bad_ready_downstream": fifo(4, 2, "n != 4 && (o_ready || n == 0)"),
  # once full, waits until empty before accepting again
  "bad_hysteresis": fifo(4, 2, "!hold", """  reg hold;
  always @(posedge clk or negedge rst_n) if (!rst_n) hold <= 0; else if (n + (i_valid && i_ready) - (o_valid && o_ready) == 4) hold <= 1; else if (n == 0) hold <= 0;
"""),
  "bad_every32": fifo(8, 3, "n != 8 && c != 31", """  reg [4:0] c;
  always @(posedge clk or negedge rst_n) if (!rst_n) c <= 0; else if (c == 31 || (i_valid && i_ready)) c <= c + 1;
"""),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n" + (SKID if b is CHAIN else ""))
