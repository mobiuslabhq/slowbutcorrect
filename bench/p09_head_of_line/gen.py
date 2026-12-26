import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def inorder(accept="tail - head < 8"):
    return """  reg [3:0] ids [0:15]; reg done [0:15]; integer head, tail, k; reg found;
""" + ar_gate(accept) + """  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin head = 0; tail = 0; end
    else begin
      if (ar_hs) begin ids[tail % 16] = m_arid; done[tail % 16] = 0; tail = tail + 1; end
      if (r_done) begin found = 0; for (k = head; k < tail; k = k + 1) if (!found && !done[k % 16] && ids[k % 16] == m_rid) begin done[k % 16] = 1; found = 1; end end
      if (head < tail && done[head % 16]) head = head + 1;
    end
"""
def banked(index, limit):
    return f"""  reg [7:0] c [0:15]; integer i;
""" + ar_gate(f"c[{index.replace('ID', 's_arid')}] < {limit}") + f"""  always @(posedge clk or negedge rst_n)
    if (!rst_n) for (i = 0; i < 16; i = i + 1) c[i] <= 0;
    else for (i = 0; i < 16; i = i + 1) c[i] <= c[i] + (ar_hs && {index.replace('ID', 'm_arid')} == i) - (r_done && {index.replace('ID', 'm_rid')} == i);
"""
V = {
  "good_wire": ar_gate("1'b1"), "good_limit8": ar_limit(8), "good_limit4": ar_limit(4),
  "good_perid2": banked("ID", 2), "good_skid": ar_stage("skid"),
  "bad_inorder": inorder(), "bad_bank": banked("ID[1:0]", 1), "bad_limit2": ar_limit(2),
  "bad_age": "  reg [7:0] cnt; integer age;\n" + ar_gate("cnt < 2 || (cnt < 8 && age < 100)") +
      ff("cnt <= 0; age <= 0;", "cnt <= cnt + ar_hs - r_done; age <= cnt == 0 ? 0 : age + 1;"),
  "bad_bank_pair": banked("ID[3:1]", 2),
}
write(__file__, RD_PORTS + R_WIRE, V)
