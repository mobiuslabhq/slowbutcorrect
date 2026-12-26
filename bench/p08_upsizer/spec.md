# p08 — 32-to-64 bit upsizer throughput

`dut` packs 32-bit write beats (s) into 64-bit beats (m). `s_addr2` is valid on the first beat of a
burst and selects the starting lane (1 = upper half). `s_last` ends a burst. Bursts have 1..9 beats.

## Performance requirement
While `s_valid` and `m_ready` stay high, one 32-bit input beat is accepted every cycle
(4 cycles of recovery allowed after either goes low), for any alignment, burst length and history.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_valid, output s_ready, input [31:0] s_data, input s_addr2, input s_last,
      output m_valid, input m_ready, output [63:0] m_data, output [7:0] m_strb, output m_last);
