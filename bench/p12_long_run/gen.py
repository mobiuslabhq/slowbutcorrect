import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast,
  output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast
);
"""
def path(kind): return stage(kind, "q", 37, "m_rvalid", "m_rready", "{m_rdata, m_rid, m_rlast}", "s_rvalid", "s_rready", "{s_rdata, s_rid, s_rlast}")
def blocked(cond, decl, reset, body):
    return decl + "  assign {s_rdata, s_rid, s_rlast} = {m_rdata, m_rid, m_rlast};\n" + \
        gate("g", "m_rvalid", "m_rready", "s_rvalid", "s_rready", cond) + "  wire hs = s_rvalid && s_rready;\n" + ff(reset, body)
V = {
  "good_wire": path("wire"), "good_reg": path("reg"), "good_skid": path("skid"), "good_fifo": path("fifo"),
  "bad_beats_4096": blocked("!(slow && gp)", "  reg [12:0] n; reg slow, gp;\n", "n <= 0; slow <= 0; gp <= 0;",
      "gp <= hs; if (hs) n <= n + 1; if (hs && n == 4095) slow <= 1;"),
  "bad_bursts_1024": blocked("!(slow && gp)", "  reg [10:0] n; reg slow, gp;\n", "n <= 0; slow <= 0; gp <= 0;",
      "gp <= hs && s_rlast; if (hs && s_rlast) n <= n + 1; if (hs && s_rlast && n == 1023) slow <= 1;"),
  "bad_pause_8192": blocked("hold == 0", "  reg [12:0] n; reg [7:0] hold;\n", "n <= 0; hold <= 0;",
      "if (hs) n <= n + 1; if (hs && n == 8191) hold <= 100; else if (hold != 0) hold <= hold - 1;"),
  "bad_stalls_256": blocked("!(slow && gp)", "  reg [8:0] n; reg slow, gp, prev;\n", "n <= 0; slow <= 0; gp <= 0; prev <= 1;",
      "gp <= hs; prev <= s_rready; if (prev && !s_rready && !slow) n <= n + 1; if (n == 256) slow <= 1;"),
}
write(__file__, HEAD, V)
