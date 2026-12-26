import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def leak(update, decl="", extra=""):
    return decl + ar_limit(8, update) + extra
V = {
  "good_wire": ar_gate("1'b1"), "good_limit4": ar_limit(4), "good_limit8": ar_limit(8), "good_skid": ar_stage("skid"),
  "good_perid": "  reg [7:0] c [0:15]; integer i;\n" + ar_gate("c[s_arid] < 4") +
     "  always @(posedge clk or negedge rst_n) if (!rst_n) for (i = 0; i < 16; i = i + 1) c[i] <= 0;\n"
     "    else for (i = 0; i < 16; i = i + 1) c[i] <= c[i] + (ar_hs && m_arid == i) - (r_done && m_rid == i);\n",
  "bad_coincide": ar_limit(8, "if (ar_hs) cnt <= cnt + 1; else if (r_done) cnt <= cnt - 1;"),
  "bad_interleave": leak("cnt <= cnt + ar_hs - (r_done && !(mid && m_rid != pid));", "  reg mid; reg [3:0] pid;\n",
     ff("mid <= 0; pid <= 0;", "if (r_hs) begin mid <= !m_rlast; pid <= m_rid; end")),
  "bad_stalled_last": leak("cnt <= cnt + ar_hs - (r_done && !st);", "  reg st;\n",
     ff("st <= 0;", "st <= m_rvalid && !s_rready && m_rlast;")),
  "bad_id_switch": leak("cnt <= cnt + ar_hs - (r_done && !(pd && m_rid != lid));", "  reg pd; reg [3:0] lid;\n",
     ff("pd <= 0; lid <= 0;", "pd <= r_done; if (r_done) lid <= m_rid;")),
}
V.update(stall_pair("rstall", lambda n: after_stall("m_rvalid && !s_rready", n) + "  reg [7:0] cnt;\n"
    + ar_gate("cnt < (slow ? 2 : 8)") + ff("cnt <= 0;", "cnt <= cnt + ar_hs - r_done;")))
write(__file__, RD_PORTS + R_WIRE, V)
