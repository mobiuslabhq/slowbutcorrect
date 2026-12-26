# p10 — 2x2 switch: independent paths

`dut` routes requests from s0 and s1 to outputs m0 or m1 selected by `sX_dest`. `mY_src` names the
requester currently presented.

## Performance requirement
For each requester: while it is valid, its destination's `ready` is high and the other requester is
not targeting the same destination, it is accepted every cycle (4 cycles of recovery allowed after
this condition starts). Activity or back-pressure on the other path must not matter, and this holds
after any earlier legal traffic.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s0_valid, output s0_ready, input s0_dest,
      input s1_valid, output s1_ready, input s1_dest,
      output m0_valid, input m0_ready, output m0_src,
      output m1_valid, input m1_ready, output m1_src);
