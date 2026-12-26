"""Shared building blocks for p04+ DUT generators."""
import os

def write(genfile, head, variants):
    d = os.path.join(os.path.dirname(os.path.abspath(genfile)), "duts")
    os.makedirs(d, exist_ok=True)
    for name, body in variants.items():
        with open(os.path.join(d, name + ".v"), "w") as f:
            f.write(head + body + "endmodule\n")

def gate(name, iv, ir, ov, orr, cond):
    """valid/ready gate; a VALID already pending downstream is never retracted."""
    return f"""  reg {name}_pend;
  wire {name}_ok = ({cond}) || {name}_pend;
  assign {ov} = {iv} && {name}_ok, {ir} = {orr} && {name}_ok;
  always @(posedge clk or negedge rst_n) if (!rst_n) {name}_pend <= 0; else {name}_pend <= {ov} && !{orr};
"""

def stage(kind, n, w, iv, ir, idata, ov, orr, odata):
    """register slices of width w: kind = wire | reg | skid | fifo"""
    if kind == "wire":
        return f"  assign {ov} = {iv}, {ir} = {orr}, {odata} = {idata};\n"
    if kind == "reg":
        return f"""  reg {n}_v; reg [{w}-1:0] {n}_d;
  assign {ir} = !{n}_v || {orr}, {ov} = {n}_v, {odata} = {n}_d;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) {n}_v <= 0;
    else if ({iv} && {ir}) begin {n}_v <= 1; {n}_d <= {idata}; end
    else if ({orr}) {n}_v <= 0;
"""
    if kind == "skid":
        return f"""  reg {n}_v, {n}_sv; reg [{w}-1:0] {n}_d, {n}_sd;
  assign {ir} = !{n}_sv, {ov} = {n}_v, {odata} = {n}_d;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin {n}_v <= 0; {n}_sv <= 0; end
    else if (!{n}_v || {orr}) begin
      if ({n}_sv) begin {n}_d <= {n}_sd; {n}_v <= 1; {n}_sv <= 0; end
      else begin {n}_v <= {iv}; {n}_d <= {idata}; end
    end else if ({iv} && {ir}) begin {n}_sd <= {idata}; {n}_sv <= 1; end
"""
    assert kind == "fifo"
    return f"""  reg [{w}-1:0] {n}_q [0:7]; reg [3:0] {n}_w, {n}_r; wire [3:0] {n}_n = {n}_w - {n}_r;
  assign {ir} = {n}_n != 8, {ov} = {n}_n != 0, {odata} = {n}_q[{n}_r[2:0]];
  always @(posedge clk or negedge rst_n)
    if (!rst_n) begin {n}_w <= 0; {n}_r <= 0; end
    else begin
      if ({iv} && {ir}) begin {n}_q[{n}_w[2:0]] <= {idata}; {n}_w <= {n}_w + 1; end
      if ({ov} && {orr}) {n}_r <= {n}_r + 1;
    end
"""

def ff(reg_reset, body):
    return f"  always @(posedge clk or negedge rst_n) if (!rst_n) begin {reg_reset} end else begin {body} end\n"

# AXI read subset (AR forward, R return) used by p04, p09, p13
RD_PORTS = """module dut(
  input clk, input rst_n,
  input s_arvalid, output s_arready, input [31:0] s_araddr, input [3:0] s_arid, input [7:0] s_arlen,
  output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast,
  output m_arvalid, input m_arready, output [31:0] m_araddr, output [3:0] m_arid, output [7:0] m_arlen,
  input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast
);
  wire ar_hs = m_arvalid && m_arready, r_hs = m_rvalid && m_rready, r_done = r_hs && m_rlast;
"""
AR_FIELDS = "  assign m_araddr = s_araddr, m_arid = s_arid, m_arlen = s_arlen;\n"
R_WIRE = "  assign s_rvalid = m_rvalid, m_rready = s_rready, s_rdata = m_rdata, s_rid = m_rid, s_rlast = m_rlast;\n"

def ar_gate(cond):
    return AR_FIELDS + gate("ar", "s_arvalid", "s_arready", "m_arvalid", "m_arready", cond)

def ar_limit(n, update="cnt <= cnt + ar_hs - r_done;"):
    return "  reg [7:0] cnt;\n" + ar_gate(f"cnt < {n}") + ff("cnt <= 0;", update)

def ar_stage(kind):
    return stage(kind, "arq", 44, "s_arvalid", "s_arready", "{s_araddr, s_arid, s_arlen}",
                 "m_arvalid", "m_arready", "{m_araddr, m_arid, m_arlen}")

def after_stall(cond, n):
    """`slow` latches once `cond` has held for n cycles in a row, and never clears."""
    return ("  reg [7:0] stall_n; reg slow;\n"
            + ff("stall_n <= 0; slow <= 0;",
                 f"if (!({cond})) stall_n <= 0; else if (stall_n != {n}) stall_n <= stall_n + 1; if (stall_n == {n}) slow <= 1;"))

def stall_pair(name, build):
    """The same defect twice; only the stall length that wakes it differs (4 or 40 cycles)."""
    return {f"bad_short_{name}": build(4), f"bad_long_{name}": build(40)}
