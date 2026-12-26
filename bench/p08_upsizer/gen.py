import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s_valid, output s_ready, input [31:0] s_data, input s_addr2, input s_last,
  output m_valid, input m_ready, output [63:0] m_data, output [7:0] m_strb, output m_last
);
"""
def up(cond="1'b1", extra="", outkind="wire"):
    core = """  reg started, lane, lov; reg [31:0] lo;
  wire cur = started ? lane : s_addr2;
  wire emit = cur || s_last;
  wire iv, ir, irr;
""" + gate("g", "s_valid", "s_ready", "iv", "irr", cond) + """
  assign irr = emit ? ir : 1'b1;
  wire cv = iv && emit;
  wire [63:0] cd = cur ? {s_data, lo} : {32'd0, s_data};
  wire [7:0] cs = cur ? {4'hF, {4{lov}}} : 8'h0F;
  wire s_hs = s_valid && s_ready;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin started <= 0; lane <= 0; lov <= 0; end
    else if (s_hs) begin lane <= !cur; started <= !s_last; lo <= s_data; lov <= !cur && !s_last; end
"""
    return core + extra + stage(outkind, "o", 73, "cv", "ir", "{cd, cs, s_last}", "m_valid", "m_ready", "{m_data, m_strb, m_last}")
def bubble(trigger, decl=""):
    return up("!(slow && gapq)", decl + "  reg slow, gapq;\n" + ff("slow <= 0; gapq <= 0;", f"gapq <= s_hs; if ({trigger}) slow <= 1;"))
V = {
  "good_comb": up(), "good_reg": up(outkind="reg"), "good_skid": up(outkind="skid"), "good_fifo": up(outkind="fifo"),
  "bad_unaligned": up("!(ua && gapq)", "  reg ua, gapq;\n" + ff("ua <= 0; gapq <= 0;", "gapq <= s_hs; if (s_hs && !started) ua <= s_addr2;")),
  "bad_unaligned_sticky": bubble("s_hs && !started && s_addr2"),
  "bad_low_end": up("!hole", "  reg hole;\n" + ff("hole <= 0;", "hole <= s_hs && s_last && !cur;")),
  "bad_after_stall": bubble("m_valid && !m_ready && m_last"),
  "bad_single": up("!hole", "  reg hole;\n" + ff("hole <= 0;", "hole <= s_hs && s_last && !started && s_addr2;")),
}
write(__file__, HEAD, V)
