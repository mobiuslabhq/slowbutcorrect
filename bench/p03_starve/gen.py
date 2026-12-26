"""p03 DUT variants (2-to-1 AR arbiter starvation)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import after_stall, stall_pair
HEAD = """module dut(
  input clk, input rst_n,
  input s0_arvalid, output s0_arready, input [31:0] s0_araddr,
  input s1_arvalid, output s1_arready, input [31:0] s1_araddr,
  output m_arvalid, input m_arready, output [31:0] m_araddr, output m_arsrc
);
"""
def arb(pick, state):  # grant is locked while m_arvalid waits, as AXI requires
    return state + f"""  reg lock, held;
  wire pick = {pick};
  wire g = lock ? held : pick;
  assign m_arvalid = g ? s1_arvalid : s0_arvalid, m_araddr = g ? s1_araddr : s0_araddr, m_arsrc = g;
  assign s0_arready = m_arready && !g, s1_arready = m_arready && g;
  wire hs = m_arvalid && m_arready, both = s0_arvalid && s1_arvalid;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin lock <= 0; held <= 0; end
    else begin lock <= m_arvalid && !m_arready; held <= g; end
"""
def ff(update, w=1, init=0):
    return f"  always @(posedge clk or negedge rst_n) if (!rst_n) p <= {init}; else {update}\n"
def weighted(k):  # s0 gets k grants for each s1 grant
    return arb(f"both ? (p == {k}) : s1_arvalid", "  reg [3:0] p;\n") + ff(f"if (hs) p <= g ? 0 : (p == {k} ? p : p + 1);")
V = {
  "good_rr": arb("both ? p : s1_arvalid", "  reg p;\n") + ff("if (hs) p <= !g;"),
  "good_w3": weighted(3),
  "good_oldest": arb("both ? p : s1_arvalid", "  reg p;\n") + ff("if (hs) p <= !g; else if (!both) p <= s1_arvalid;"),
  "bad_fixed": arb("!s0_arvalid", ""),
  "bad_w7": weighted(7),
  "bad_sticky": arb("(p ? s1_arvalid : !s0_arvalid)", "  reg p;\n") + ff("if (hs) p <= g;"),
  # pointer rotates every cycle instead of every grant: starves one side only for some ready patterns
  "bad_free_ptr": arb("both ? p : s1_arvalid", "  reg p;\n") + ff("p <= !p;"),
}
V.update(stall_pair("arstall", lambda n: after_stall("!m_arready", n)
    + arb("both ? p && !slow : s1_arvalid", "  reg p;\n") + ff("if (hs) p <= !g;")))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
