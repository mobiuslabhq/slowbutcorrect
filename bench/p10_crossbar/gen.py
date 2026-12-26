import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

HEAD = """module dut(
  input clk, input rst_n,
  input s0_valid, output s0_ready, input s0_dest,
  input s1_valid, output s1_ready, input s1_dest,
  output m0_valid, input m0_ready, output m0_src,
  output m1_valid, input m1_ready, output m1_src
);
  wire a0 = s0_valid && !s0_dest, b0 = s1_valid && !s1_dest, a1 = s0_valid && s0_dest, b1 = s1_valid && s1_dest;
"""
def xbar(en0="1'b1", en1="1'b1", pick="rr", extra="", i0="1'b1", i1="1'b1"):
    s = ""
    for o in "01":
        p = {"rr": f"p{o}", "prio0": "1'b0", "prio1": "1'b1"}[pick]
        s += f"""  reg p{o}, lock{o}, held{o};
  wire g{o} = lock{o} ? held{o} : (a{o} && b{o} ? {p} : b{o});
  wire raw{o} = g{o} ? b{o} && ok1 : a{o} && ok0;
"""
    s = "  wire ok0, ok1;\n" + s
    for o, en in (("0", en0), ("1", en1)):
        s += f"""  reg pend{o};
  assign m{o}_valid = raw{o} && (({en}) || pend{o}), m{o}_src = g{o};
  wire hs{o} = m{o}_valid && m{o}_ready;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin p{o} <= 0; lock{o} <= 0; held{o} <= 0; pend{o} <= 0; end
    else begin lock{o} <= m{o}_valid && !m{o}_ready; held{o} <= g{o}; pend{o} <= m{o}_valid && !m{o}_ready; if (hs{o}) p{o} <= !g{o}; end
"""
    s += f"""  assign ok0 = ({i0}), ok1 = ({i1});
  assign s0_ready = s0_dest ? hs1 && !g1 : hs0 && !g0;
  assign s1_ready = s1_dest ? hs1 && g1 : hs0 && g0;
"""
    return extra + s
TURN = "  reg t;\n" + ff("t <= 0;", "t <= !t;")
def penalty(i):  # extra wait on one requester after its destination changes
    return f"""  reg last{i}; reg [2:0] w{i};
  wire chg{i} = s{i}_valid && s{i}_dest != last{i};
""" + ff(f"last{i} <= 0; w{i} <= 0;", f"if (chg{i} && w{i} == 6) begin last{i} <= s{i}_dest; w{i} <= 0; end else if (chg{i}) w{i} <= w{i} + 1; else w{i} <= 0;")
V = {
  "good_rr": xbar(), "good_prio0": xbar(pick="prio0"), "good_prio1": xbar(pick="prio1"),
  "good_busy_blind": xbar(en0="s0_valid || s1_valid", en1="s0_valid || s1_valid"),
  "bad_turns": xbar(en0="!(s0_valid && s1_valid) || !t", en1="!(s0_valid && s1_valid) || t", extra=TURN),
  "bad_m0_blocks_m1": xbar(en1="!(raw0 && !m0_ready)"),
  "bad_m1_blocks_m0": xbar(en0="!(m1_valid && !m1_ready)"),
  "bad_after_conflict": xbar(en0="!hit || !(s0_valid && s1_valid) || !t", en1="!hit || !(s0_valid && s1_valid) || t",
      extra="  reg hit;\n" + TURN + ff("hit <= 0;", "if (s0_valid && s1_valid && s0_dest == s1_dest) hit <= 1;")),
  "bad_dest_switch": xbar(extra=penalty(1), i1="!chg1"),
}
V.update(stall_pair("mstall", lambda n: xbar(en0="!slow || !(s0_valid && s1_valid) || !t", en1="!slow || !(s0_valid && s1_valid) || t",
    extra=TURN + after_stall("m0_valid && !m0_ready", n))))
write(__file__, HEAD, V)
