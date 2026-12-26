# p18 — Urgent-port latency in a 2-input arbiter

`dut` merges an urgent valid/ready input (h) and a normal input (l) into one output.
`o_src` is 1 for a beat taken from h.

## Performance requirement
While `o_ready` is held high, `h_valid` must never be high with `h_ready` low for more than 2
consecutive cycles, whatever the traffic on l. (l may wait while h is busy.)

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input h_valid, output h_ready, input [31:0] h_data,
      input l_valid, output l_ready, input [31:0] l_data,
      output o_valid, input o_ready, output [31:0] o_data, output o_src);
