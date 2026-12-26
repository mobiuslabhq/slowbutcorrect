# p17 — Read latency for every address

`dut` is a read-only memory with single-beat reads: one AR handshake, then one R beat with the data.
R beats return in AR order. `ar_addr` is a byte address; any 16-bit value is a legal request.

## Performance requirement
In this problem `r_ready` is tied high (keep it 1 for the whole test).
1. `ar_ready` is high every cycle (a new read can be accepted every cycle).
2. The R beat of each read is presented (`r_valid` high) at most 2 cycles after its AR handshake
   (handshake in cycle t, `r_valid` by cycle t+2).
This holds for any address and any sequence of addresses.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input ar_valid, output ar_ready, input [15:0] ar_addr,
      output r_valid, input r_ready, output [31:0] r_data);
