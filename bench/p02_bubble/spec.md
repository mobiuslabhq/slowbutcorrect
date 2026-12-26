# p02 — AXI read data throughput

`dut` forwards the AXI4 R channel from m (data source) to s (data sink).

## Performance requirement
While the source holds `m_rvalid` high and the sink holds `s_rready` high, one beat is delivered
on s every cycle, for any burst length. A fixed start-up latency is free. After the sink releases
back-pressure, full rate must be restored within 4 cycles and kept.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input m_rvalid, output m_rready, input [31:0] m_rdata, input [3:0] m_rid, input m_rlast,
      output s_rvalid, input s_rready, output [31:0] s_rdata, output [3:0] s_rid, output s_rlast);
