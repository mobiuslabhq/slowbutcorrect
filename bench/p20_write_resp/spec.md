# p20 — Write response latency

`dut` is a write slave for single-beat writes. A write is one AW handshake and one W handshake, in
either order (the n-th AW goes with the n-th W). B responses return in write order.

## Performance requirement
1. `aw_ready` and `w_ready` are high in every cycle in which `b_ready` has been high for the previous
   16 cycles, as long as neither channel is more than 4 handshakes ahead of the other.
2. The B of each write is presented (`b_valid` high) at most 2 cycles after the latest of: its AW
   handshake, its W handshake, and the B handshake of the previous write. This is required only when
   `b_ready` stays high over that whole period.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input aw_valid, output aw_ready, input [15:0] aw_addr,
      input w_valid, output w_ready, input [31:0] w_data,
      output b_valid, input b_ready);
