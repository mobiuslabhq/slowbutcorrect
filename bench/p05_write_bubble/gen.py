import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s_awvalid, output s_awready, input [7:0] s_awlen, output m_awvalid, input m_awready, output [7:0] m_awlen,
  input s_wvalid, output s_wready, input [31:0] s_wdata, input s_wlast,
  output m_wvalid, input m_wready, output [31:0] m_wdata, output m_wlast,
  input m_bvalid, output m_bready, output s_bvalid, input s_bready
);
  assign s_bvalid = m_bvalid, m_bready = s_bready;
  wire aw_hs = m_awvalid && m_awready, w_hs = m_wvalid && m_wready, b_hs = m_bvalid && m_bready;
"""
AW = "  assign m_awlen = s_awlen, m_awvalid = s_awvalid, s_awready = m_awready;\n"
def W(kind): return stage(kind, "wq", 33, "s_wvalid", "s_wready", "{s_wdata, s_wlast}", "m_wvalid", "m_wready", "{m_wdata, m_wlast}")
def wblock(cond): return "  assign {m_wdata, m_wlast} = {s_wdata, s_wlast};\n" + gate("w", "s_wvalid", "s_wready", "m_wvalid", "m_wready", cond)
def awgate(cond): return "  assign m_awlen = s_awlen;\n" + gate("aw", "s_awvalid", "s_awready", "m_awvalid", "m_awready", cond)
def halfrate(trigger, decl=""):
    return decl + "  reg slow, gap;\n" + AW + wblock("!(slow && gap)") + ff("slow <= 0; gap <= 0;", f"gap <= w_hs; if ({trigger}) slow <= 1;")
CNT = "  integer na, nb;\n" + ff("na <= 0; nb <= 0;", "na <= na + aw_hs; nb <= nb + b_hs;")
V = {
  "good_wire": AW + W("wire"), "good_wreg": AW + W("reg"), "good_wskid": AW + W("skid"), "good_wfifo": AW + W("fifo"),
  "good_awlimit4": "  integer na, nb;\n" + awgate("na - nb < 4") + ff("na <= 0; nb <= 0;", "na <= na + aw_hs; nb <= nb + b_hs;") + W("wire"),
  "bad_data_first": halfrate("w_hs && na == nl", "  integer na, nl;\n" + ff("na <= 0; nl <= 0;", "na <= na + aw_hs; nl <= nl + (w_hs && m_wlast);")),
  "bad_bstall_slow": halfrate("m_bvalid && !s_bready"),
  "bad_bstall_serial": "  reg hit; integer na, nb;\n" + awgate("!hit || na - nb < 1") +
      ff("hit <= 0; na <= 0; nb <= 0;", "na <= na + aw_hs; nb <= nb + b_hs; if (m_bvalid && !s_bready) hit <= 1;") + W("wire"),
  "bad_last_gap": "  integer na, nl; reg [1:0] h;\n" + AW + wblock("h == 0") +
      ff("na <= 0; nl <= 0; h <= 0;", "na <= na + aw_hs; nl <= nl + (w_hs && m_wlast); if (w_hs && m_wlast && na <= nl) h <= 3; else if (h != 0) h <= h - 1;"),
}
# W: half rate once m_wready has been low for n cycles. B: one write at a time once B has been stalled for n cycles
V.update(stall_pair("wstall", lambda n: after_stall("!m_wready", n) + "  reg gap;\n" + AW + wblock("!(slow && gap)") + ff("gap <= 0;", "gap <= w_hs;")))
V.update(stall_pair("bstall", lambda n: after_stall("m_bvalid && !s_bready", n) + "  integer na, nb;\n" + awgate("!slow || na - nb < 1")
    + ff("na <= 0; nb <= 0;", "na <= na + aw_hs; nb <= nb + b_hs;") + W("wire")))
write(__file__, HEAD, V)
