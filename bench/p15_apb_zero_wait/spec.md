# p15 — APB register slave without wait states

`dut` is an APB slave with 64 32-bit registers (`paddr[7:2]` selects one). A transfer is a setup
cycle (`psel` && !`penable`) followed by access cycles (`psel` && `penable`) until `pready`.

## Performance requirement
Every transfer completes in its first access cycle: `pready` is high whenever `psel` && `penable`.
This holds for reads and writes, any address, any order of transfers, with or without idle cycles
between transfers.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.
If the dut inserts a wait state, keep the APB signals stable until `pready`.

## Ports
    module dut(input clk, rst_n,
      input psel, input penable, input pwrite, input [7:0] paddr, input [31:0] pwdata,
      output [31:0] prdata, output pready);
