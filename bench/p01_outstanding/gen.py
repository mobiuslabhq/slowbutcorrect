"""p01 DUT variants (outstanding reads)."""
PORTS = """module dut(
  input clk, input rst_n,
  input s_arvalid, output s_arready, input [31:0] s_araddr, input [3:0] s_arid, input [7:0] s_arlen,
  output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast,
  output m_arvalid, input m_arready, output [31:0] m_araddr, output [3:0] m_arid, output [7:0] m_arlen,
  input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast
);
  assign s_rvalid = m_rvalid, m_rready = s_rready, s_rdata = m_rdata, s_rid = m_rid, s_rlast = m_rlast;
  wire ar_hs = m_arvalid && m_arready, r_done = m_rvalid && m_rready && m_rlast;
"""
WIRE = "  assign m_araddr = s_araddr, m_arid = s_arid, m_arlen = s_arlen;\n"
def gate(cond, extra=""):
    return WIRE + extra + f"""  wire ok = {cond};
  assign m_arvalid = s_arvalid && ok, s_arready = m_arready && ok;
"""
def limit(n):
    return gate(f"cnt < {n}", """  reg [7:0] cnt;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) cnt <= 0; else cnt <= cnt + ar_hs - r_done;
""")
def pipe(depth):  # registered AR pipeline: more latency, still compliant
    s = f"""  reg [{depth}-1:0] v; reg [43:0] d [0:{depth}-1];
  wire [{depth}:0] rdy; assign rdy[{depth}] = m_arready;
  genvar i;
  generate for (i = 0; i < {depth}; i = i + 1) begin : st
    assign rdy[i] = !v[i] || rdy[i+1];
    always @(posedge clk or negedge rst_n)
      if (!rst_n) v[i] <= 0;
      else if (rdy[i]) begin
        v[i] <= (i == 0) ? s_arvalid : v[i == 0 ? 0 : i-1];
        d[i] <= (i == 0) ? {{s_araddr, s_arid, s_arlen}} : d[i == 0 ? 0 : i-1];
      end
  end endgenerate
  assign s_arready = rdy[0], m_arvalid = v[{depth}-1];
  assign {{m_araddr, m_arid, m_arlen}} = d[{depth}-1];
"""
    return s
SAME_ID = gate("!busy[s_arid]", """  reg [15:0] busy;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) busy <= 0;
    else begin
      if (r_done) busy[m_rid] <= 0;
      if (ar_hs) busy[m_arid] <= 1;
    end
""")
V = {
  "good_wire": WIRE + "  assign m_arvalid = s_arvalid, s_arready = m_arready;\n",
  "good_limit4": limit(4), "good_limit8": limit(8), "good_pipe1": pipe(1), "good_pipe3": pipe(3),
  "bad_limit1": limit(1), "bad_limit2": limit(2), "bad_limit3": limit(3), "bad_same_id": SAME_ID,
}
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for name, body in V.items():
    with open(os.path.join(D, name + ".v"), "w") as f: f.write(PORTS + body + "endmodule\n")
