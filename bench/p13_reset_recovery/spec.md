# p13 — full performance after any reset

`dut` forwards AXI4 reads (AR s to m, R m to s). Reset (`rst_n` low for several cycles, all VALIDs
dropped) may be applied at any moment, including during transfers.

## Performance requirement
After every reset: (1) at least 4 reads can be outstanding downstream, and (2) while `m_rvalid` and
`s_rready` are high one beat per cycle is delivered (4 cycles of recovery allowed).

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_arvalid, output s_arready, input [31:0] s_araddr, input [3:0] s_arid, input [7:0] s_arlen,
      output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast,
      output m_arvalid, input m_arready, output [31:0] m_araddr, output [3:0] m_arid, output [7:0] m_arlen,
      input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast);
