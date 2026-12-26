import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s0_arvalid, output s0_arready, input [7:0] s0_arlen,
  input s1_arvalid, output s1_arready, input [7:0] s1_arlen,
  output m_arvalid, input m_arready, output [7:0] m_arlen, output m_arsrc
);
  wire both = s0_arvalid && s1_arvalid;
"""
def arb(pick, state):
    return state + f"""  reg lock, held;
  wire pick = {pick};
  wire g = lock ? held : pick;
  assign m_arvalid = g ? s1_arvalid : s0_arvalid, m_arlen = g ? s1_arlen : s0_arlen, m_arsrc = g;
  assign s0_arready = m_arready && !g, s1_arready = m_arready && g;
  wire hs = m_arvalid && m_arready;
""" + ff("lock <= 0; held <= 0;", "lock <= m_arvalid && !m_arready; held <= g;")
def deficit(sel="d > 0", width=10, beats0="(s0_arlen + 8'd1)", beats1="(s1_arlen + 8'd1)", when="hs"):
    st = f"  reg signed [{width}-1:0] d; reg t;\n"
    return arb(f"both ? ({sel}) : s1_arvalid", st) + ff("d <= 0; t <= 0;",
        f"if (hs) t <= !g; if (!both) d <= 0; else if ({when}) d <= g ? d - $signed({{1'b0, {beats1}}}) : d + $signed({{1'b0, {beats0}}});")
TOT = "  integer a0, a1;\n"
V = {
  "good_deficit": deficit(), "good_deficit_ge": deficit("d >= 0"), "good_deficit_tie": deficit("d > 0 || (d == 0 && t)"),
  "good_totals": arb("both ? (a1 < a0) : s1_arvalid", TOT) + ff("a0 <= 0; a1 <= 0;",
      "if (!both) begin a0 <= 0; a1 <= 0; end else if (hs) begin if (g) a1 <= a1 + s1_arlen + 1; else a0 <= a0 + s0_arlen + 1; end"),
  "bad_per_request": arb("both ? p : s1_arvalid", "  reg p;\n") + ff("p <= 0;", "if (hs) p <= !g;"),
  "bad_charge_waiting": deficit(width=16, when="m_arvalid"),
  "bad_narrow": deficit(width=5),
  "bad_len_trunc": deficit(beats0="(s0_arlen[2:0] + 4'd1)", beats1="(s1_arlen[2:0] + 4'd1)"),
  "bad_len_swapped": deficit(beats0="(s1_arlen + 8'd1)", beats1="(s0_arlen + 8'd1)"),
}
write(__file__, HEAD, V)
