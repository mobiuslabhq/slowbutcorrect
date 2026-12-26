# p11 — AXI read to APB bridge without idle cycles

`dut` turns read requests on s into APB transfers (setup: `psel` && !`penable`; access: `penable`
until `pready`). Read data handling is outside this problem.

## Performance requirement
While `s_arvalid` is held high (a new address after each handshake), `psel` stays high every cycle:
the next setup phase follows the completing access cycle immediately. After `s_arvalid` has been low,
4 cycles of restart latency are allowed. Any addresses, wait states and history.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_arvalid, output s_arready, input [31:0] s_araddr,
      output psel, output penable, output [31:0] paddr, input pready);
