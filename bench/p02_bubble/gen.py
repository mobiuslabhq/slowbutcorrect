"""p02 DUT variants (AXI R channel throughput)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import after_stall, stall_pair
HEAD = """module dut(
  input clk, input rst_n,
  input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast,
  output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast
);
  wire [36:0] in = {m_rdata, m_rid, m_rlast};
"""
def gated(block, decl):  # combinational path with an injected block condition
    return decl + f"""  assign s_rvalid = m_rvalid && !({block}), m_rready = s_rready && !({block});
  assign {{s_rdata, s_rid, s_rlast}} = in;
  wire hs = s_rvalid && s_rready;
"""
def reg1(ready):
    return f"""  reg v; reg [36:0] d;
  assign m_rready = {ready}, s_rvalid = v, {{s_rdata, s_rid, s_rlast}} = d;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) v <= 0;
    else if (m_rvalid && m_rready) begin v <= 1; d <= in; end
    else if (s_rready) v <= 0;
"""
SKID = """  reg v, sv; reg [36:0] d, sd;
  assign m_rready = !sv, s_rvalid = v, {s_rdata, s_rid, s_rlast} = d;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin v <= 0; sv <= 0; end
    else if (!v || s_rready) begin
      if (sv) begin d <= sd; v <= 1; sv <= 0; end
      else begin v <= m_rvalid; d <= in; end
    end else if (m_rvalid && m_rready) begin sd <= in; sv <= 1; end
"""
FIFO = """  reg [36:0] q [0:7]; reg [3:0] w, r; wire [3:0] n = w - r;
  assign m_rready = n != 8, s_rvalid = n != 0, {s_rdata, s_rid, s_rlast} = q[r[2:0]];
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin w <= 0; r <= 0; end
    else begin
      if (m_rvalid && m_rready) begin q[w[2:0]] <= in; w <= w + 1; end
      if (s_rvalid && s_rready) r <= r + 1;
    end
"""
V = {
  "good_wire": gated("1'b0", ""),
  "good_reg": reg1("!v || s_rready"), "good_skid": SKID, "good_fifo8": FIFO,
  "bad_half": reg1("!v"),
  "bad_after_last": gated("gap", "  reg gap;\n") + "  always @(posedge clk or negedge rst_n) if (!rst_n) gap <= 0; else gap <= hs && s_rlast;\n",
  "bad_every64": gated("c == 64", "  reg [6:0] c;\n") + "  always @(posedge clk or negedge rst_n) if (!rst_n) c <= 0; else if (c == 64) c <= 0; else if (hs) c <= c + 1;\n",
  # after any sink stall, inserts a bubble after every beat until the source goes idle
  "bad_after_stall": gated("slow && gap", "  reg slow, gap;\n") + """  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin slow <= 0; gap <= 0; end
    else begin gap <= hs; if (!m_rvalid) slow <= 0; else if (!s_rready) slow <= 1; end
""",
}
V.update(stall_pair("rstall", lambda n: gated("slow && gap", after_stall("!s_rready", n) + "  reg gap;\n")
    + "  always @(posedge clk or negedge rst_n) if (!rst_n) gap <= 0; else gap <= hs;\n"))
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
