# p19 — Wake-up latency of a stream stage

`dut` passes a valid/ready stream through. It may power down its internals while it has no work.

## Performance requirement
While `o_ready` is held high: whenever `i_valid` has been high for 4 or more consecutive cycles,
`o_valid` is high. This must hold after idle periods of any length.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input i_valid, output i_ready, input [31:0] i_data,
      output o_valid, input o_ready, output [31:0] o_data);
