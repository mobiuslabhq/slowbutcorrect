"""p15 DUT variants (APB register slave without wait states)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input psel, input penable, input pwrite, input [7:0] paddr, input [31:0] pwdata,
  output [31:0] prdata, output pready);
  reg [31:0] m [0:63];
  wire done = psel && penable && pready;
  always @(posedge clk) if (done && pwrite) m[paddr[7:2]] <= pwdata;
"""
def waits(need, extra=""):  # one wait state on the first access cycle when `need` holds
    return extra + f"""  reg waited;
  assign prdata = m[paddr[7:2]], pready = !(psel && penable && ({need}) && !waited);
  always @(posedge clk or negedge rst_n) if (!rst_n) waited <= 0; else waited <= psel && penable && !pready;
"""
REGRD = """  reg [31:0] rd;
  assign prdata = rd, pready = 1'b1;
  always @(posedge clk) if (psel && !penable) rd <= m[paddr[7:2]];
"""
V = {
  "good_const": "  assign prdata = m[paddr[7:2]], pready = 1'b1;\n",
  "good_access": "  assign prdata = m[paddr[7:2]], pready = psel && penable;\n",
  "good_regread": REGRD,
  "bad_high": waits("paddr >= 8'hC0"),
  "bad_refresh": waits("cnt == 0", """  reg [5:0] cnt;
  always @(posedge clk or negedge rst_n) if (!rst_n) cnt <= 1; else cnt <= cnt + 1;
"""),
  # read of the address the previous transfer wrote stalls one cycle (no forwarding)
  "bad_raw": waits("!pwrite && lv && paddr[7:2] == la", """  reg lv; reg [5:0] la;
  always @(posedge clk or negedge rst_n) if (!rst_n) lv <= 0; else if (done) begin lv <= pwrite; la <= paddr[7:2]; end
"""),
  # setup right after a completing access (no idle cycle) costs one wait state
  "bad_b2b": waits("b2b", """  reg d1, b2b;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin d1 <= 0; b2b <= 0; end
    else begin d1 <= done; if (psel && !penable) b2b <= d1; end
"""),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
