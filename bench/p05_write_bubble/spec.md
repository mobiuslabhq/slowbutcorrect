# p05 — write throughput under any channel ordering

`dut` forwards AXI4 write address (AW) and write data (W) from s to m, and write responses (B) from m to s.
W data may legally arrive before, with, or after its AW. `s_bready` may be held low for any time.

## Performance requirement
1. While `s_wvalid` and `m_wready` are both high, one W beat per cycle moves downstream
   (4 cycles of recovery are allowed after either goes low).
2. At least 4 write addresses can be accepted downstream without any B response having returned.
Both hold after any earlier legal traffic.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_awvalid, output s_awready, input [7:0] s_awlen, output m_awvalid, input m_awready, output [7:0] m_awlen,
      input s_wvalid, output s_wready, input [31:0] s_wdata, input s_wlast,
      output m_wvalid, input m_wready, output [31:0] m_wdata, output m_wlast,
      input m_bvalid, output m_bready, output s_bvalid, input s_bready);
