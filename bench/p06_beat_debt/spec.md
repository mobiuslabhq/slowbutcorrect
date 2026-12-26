# p06 — arbiter bandwidth share in beats

`dut` arbitrates two read-address requesters onto port m. `m_arlen`+1 is the burst length in beats
(requests use `arlen` 0..15). `m_arsrc` names the winner.

## Performance requirement
While both requesters request continuously, over **any** interval the number of beats granted to s0
and to s1 differ by at most 32, for any burst-length mix (which may change over time) and any
`m_arready` pattern.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s0_arvalid, output s0_arready, input [7:0] s0_arlen,
      input s1_arvalid, output s1_arready, input [7:0] s1_arlen,
      output m_arvalid, input m_arready, output [7:0] m_arlen, output m_arsrc);
