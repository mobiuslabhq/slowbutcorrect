import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

RGATE = "  assign s_rdata = m_rdata, s_rid = m_rid, s_rlast = m_rlast;\n"
def rgate(cond): return RGATE + gate("r", "m_rvalid", "m_rready", "s_rvalid", "s_rready", cond)
def poison_r(trigger_decl, trigger):  # half-rate R forever after a reset that hit `trigger`
    return trigger_decl + "  reg sick = 0; reg gp;\n  always @(posedge clk) if (!rst_n && " + trigger + ") sick <= 1;\n" + \
        ar_gate("1'b1") + rgate("!(sick && gp)") + ff("gp <= 0;", "gp <= r_hs;")
V = {
  "good_wire": ar_gate("1'b1") + R_WIRE, "good_limit4": ar_limit(4) + R_WIRE, "good_limit8": ar_limit(8) + R_WIRE,
  "good_arskid": ar_stage("skid") + R_WIRE,
  "bad_count_kept": "  reg [7:0] cnt = 0;\n" + ar_gate("cnt < 8") + "  always @(posedge clk) if (rst_n) cnt <= cnt + ar_hs - r_done;\n" + R_WIRE,
  "bad_mid_burst": poison_r("  reg mid = 0;\n  always @(posedge clk) if (rst_n && r_hs) mid <= !m_rlast;\n", "mid"),
  "bad_r_stalled": poison_r("  reg rs = 0;\n  always @(posedge clk) if (rst_n) rs <= m_rvalid && !s_rready;\n", "rs"),
  "bad_ar_pending": "  reg ap = 0, sick = 0;\n  always @(posedge clk) if (rst_n) ap <= s_arvalid && !s_arready; else if (ap) sick <= 1;\n"
      "  reg [7:0] cnt;\n" + ar_gate("sick ? cnt < 2 : cnt < 8") + ff("cnt <= 0;", "cnt <= cnt + ar_hs - r_done;") + R_WIRE,
}
write(__file__, RD_PORTS, V)
