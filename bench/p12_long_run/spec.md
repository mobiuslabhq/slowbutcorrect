# p12 — read data throughput must survive long runs

`dut` forwards the AXI4 R channel from m to s.

## Performance requirement
While `m_rvalid` and `s_rready` are high, one beat is delivered every cycle (4 cycles of recovery
allowed after either goes low). This holds for arbitrarily long operation and any history.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast,
      output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast);
