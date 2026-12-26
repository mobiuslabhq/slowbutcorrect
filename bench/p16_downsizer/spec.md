# p16 — 64-to-32 stream downsizer throughput

`dut` splits each 64-bit input beat into two 32-bit output beats (low half first). `o_last` is set on
the second half of an input beat that had `i_last`.

## Performance requirement
While the source holds `i_valid` high and the sink holds `o_ready` high, one output beat is delivered
every cycle, for any packet length. A fixed start-up latency is free. After the sink releases
back-pressure, full rate must be restored within 4 cycles and kept.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input i_valid, output i_ready, input [63:0] i_data, input i_last,
      output o_valid, input o_ready, output [31:0] o_data, output o_last);
