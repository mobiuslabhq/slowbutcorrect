import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s_arvalid, output s_arready, input [31:0] s_araddr, input [7:0] s_arlen,
  output m_arvalid, input m_arready, output [31:0] m_araddr, output [7:0] m_arlen,
  input m_rvalid, input m_rlast
);
"""
def split(cond, extra="", out="wire", outkind=None):
    core = """  reg second;
  wire [10:0] room = 11'd1024 - {1'b0, s_araddr[11:2]};
  wire crosses = {3'b0, s_arlen} + 11'd1 > room;
  wire [31:0] a = second ? {s_araddr[31:12] + 20'd1, 12'd0} : s_araddr;
  wire [7:0] l = second ? s_arlen - room[7:0] : crosses ? room[7:0] - 8'd1 : s_arlen;
  wire last_piece = second || !crosses;
  wire iv = s_arvalid;
  wire ir, cv, cr;
  assign s_arready = ir && last_piece;
""" + gate("g", "iv", "ir", "cv", "cr", cond) + """
  wire c_hs = cv && cr, m_hs = m_arvalid && m_arready, r_end = m_rvalid && m_rlast;
  integer pend;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin second <= 0; pend <= 0; end
    else begin if (c_hs) second <= !last_piece; pend <= pend + m_hs - r_end; end
"""
    return core + extra + stage(outkind or "wire", "o", 40, "cv", "cr", "{a, l}", "m_arvalid", "m_arready", "{m_araddr, m_arlen}")
def delay(n):
    return split("w == 0", "  reg [3:0] w;\n" + ff("w <= 0;", f"if (c_hs && !last_piece) w <= {n}; else if (w != 0) w <= w - 1;"))
V = {
  "good_split": split("1'b1"), "good_gap1": delay(1), "good_gap3": delay(3),
  "good_regout": split("1'b1", outkind="reg"), "good_skidout": split("1'b1", outkind="skid"),
  "bad_wait_always": split("!second || pend == 0"),
  "bad_wait_short": split("!second || !one || pend == 0", "  reg one;\n" + ff("one <= 0;", "if (c_hs && !last_piece) one <= room == 1;")),
  "bad_wait_long": split("!second || !lng || pend == 0", "  reg lng;\n" + ff("lng <= 0;", "if (c_hs && !last_piece) lng <= room > 8;")),
  "bad_serial_after": split("!hit || pend == 0", "  reg hit;\n" + ff("hit <= 0;", "if (c_hs && !last_piece) hit <= 1;")),
  "bad_wait_rbusy": split("!second || !m_rvalid"),
}
write(__file__, HEAD, V)
