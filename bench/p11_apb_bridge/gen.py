import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s_arvalid, output s_arready, input [31:0] s_araddr,
  output psel, output penable, output [31:0] paddr, input pready
);
"""
def bridge(kind="wire", cond="1'b1", extra=""):
    pre = "  wire qv, qr; wire [31:0] qa;\n" + stage(kind, "q", 32, "s_arvalid", "s_arready", "s_araddr", "qv", "qr", "qa")
    core = "  reg en; wire done = en && pready;\n" + gate("g", "qv", "qr", "psel", "done", cond) + \
           "  assign penable = en, paddr = qa;\n" + ff("en <= 0;", "en <= psel && !done;")
    # gate() drives qr = done && ok
    return pre + extra + core
def idle(trigger, decl="", more=""):
    return bridge(cond="!hole", extra=decl + "  reg hole;\n" + ff("hole <= 0;", f"hole <= done && ({trigger}); {more}"))
V = {
  "good_direct": bridge(), "good_reg": bridge("reg"), "good_skid": bridge("skid"), "good_fifo": bridge("fifo"),
  "bad_idle": idle("1'b1"),
  "bad_after_wait": idle("waited", "  reg waited;\n" + ff("waited <= 0;", "waited <= en && !pready;")),
  "bad_every16": idle("n[3:0] == 15", "  reg [7:0] n;\n", "if (!rst_n) ; if (done) n <= n + 1;"),
  "bad_page_change": idle("paddr[12]", ""),
  "bad_after_pause": idle("slow", "  reg seen, slow;\n" + ff("seen <= 0; slow <= 0;", "if (done) seen <= 1; if (seen && !s_arvalid) slow <= 1;")),
}
V["bad_every16"] = bridge(cond="!hole", extra="  reg [7:0] n; reg hole;\n" + ff("n <= 0; hole <= 0;", "hole <= done && n[3:0] == 15; if (done) n <= n + 1;"))
V.update(stall_pair("pstall", lambda n: bridge(cond="!hole", extra="  reg hole;\n" + ff("hole <= 0;", "hole <= done && slow;")
    + after_stall("en && !pready", n))))
write(__file__, HEAD, V)
