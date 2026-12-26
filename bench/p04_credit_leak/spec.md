# p04 — outstanding capacity must not degrade

`dut` forwards AXI4 read requests (AR) from s to m and read data (R) from m to s.
Responses of different IDs may be interleaved beat by beat; same-ID responses stay in order.

## Performance requirement
At any point in time, after all earlier reads have completed, at least 4 reads can again be
outstanding downstream at once. This must hold after any amount and any shape of earlier legal traffic.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_arvalid, output s_arready, input [31:0] s_araddr, input [3:0] s_arid, input [7:0] s_arlen,
      output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast,
      output m_arvalid, input m_arready, output [31:0] m_araddr, output [3:0] m_arid, output [7:0] m_arlen,
      input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast);
