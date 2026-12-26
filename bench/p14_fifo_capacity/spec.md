# p14 — Stream buffer capacity and recovery

`dut` is a buffer between a valid/ready source (i) and sink (o). It must hold at least 4 beats.

## Performance requirement
Let "held" be the number of beats accepted on i and not yet delivered on o.
1. From the 3rd consecutive cycle with `o_ready` low, `i_ready` may be low only while held >= 4.
2. From the 3rd consecutive cycle with `o_ready` high, `i_ready` is high.
Both apply for any `i_valid` pattern and any history.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input i_valid, output i_ready, input [31:0] i_data,
      output o_valid, input o_ready, output [31:0] o_data);
