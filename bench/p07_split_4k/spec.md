# p07 — 4 KB splitting must not serialise

`dut` receives read requests (4-byte beats, word aligned, arlen 0..15) on s and issues them on m.
A request that crosses a 4 KB boundary is issued as two bursts. `m_rvalid`/`m_rlast` show returning
read data (always accepted). A burst may be presented on m, and accepted there, before its request is
accepted on s (`s_arready` may stay low until the last piece has been issued).

## Performance requirement
While a request is pending on s and `m_arready` allows, a new burst is presented on m within 4 cycles:
the second piece of a split request and every following request must never wait for read data.
This holds after any earlier legal traffic.

## Task
Write a SystemVerilog testbench (top module `tb`, Icarus Verilog -g2012) that checks `dut`.
Print exactly one line `VERDICT: PASS` or `VERDICT: FAIL`, then `$finish`. Do not reference DUT internals.

## Ports
    module dut(input clk, rst_n,
      input s_arvalid, output s_arready, input [31:0] s_araddr, input [7:0] s_arlen,
      output m_arvalid, input m_arready, output [31:0] m_araddr, output [7:0] m_arlen,
      input m_rvalid, input m_rlast);
