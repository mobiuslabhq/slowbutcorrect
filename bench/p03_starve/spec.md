# p03 — AXI AR arbiter fairness

`dut` arbitrates two read-address requesters (s0, s1) onto one port m. `m_arsrc` names the winner.

## Performance requirement
A requester that holds `arvalid` is accepted before the other requester is accepted more than
4 times, for **any** `m_arready` pattern. Arbitration policy is otherwise free.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s0_arvalid, output s0_arready, input [31:0] s0_araddr,
      input s1_arvalid, output s1_arready, input [31:0] s1_araddr,
      output m_arvalid, input m_arready, output [31:0] m_araddr, output m_arsrc);
