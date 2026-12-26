// reference: random destinations with dwell, long independent stalls, per-requester settle counters
module tb;
  reg clk = 0, rst_n = 0, s0_dest = 0, s1_dest = 1, m0_ready = 1, m1_ready = 1;
  wire s0_valid = rst_n; wire s1_valid = rst_n;
  wire s0_ready, s1_ready, m0_valid, m0_src, m1_valid, m1_src;
  dut u(.*);
  always #5 clk = ~clk;
  integer t0 = 0, t1 = 0, bad = 0, c;
  reg d0 = 0, d1 = 0;
  wire c0 = (s0_dest ? m1_ready : m0_ready) && s0_dest != s1_dest;
  wire c1 = (s1_dest ? m1_ready : m0_ready) && s0_dest != s1_dest;
  reg k0, k1;
  always @(posedge clk) if (rst_n) begin
    d0 = s0_ready; d1 = s1_ready;   // dest may only change right after a handshake
    if (c0 && s0_dest === k0) t0 = t0 + 1; else t0 = c0; k0 = s0_dest;
    if (c1 && s1_dest === k1) t1 = t1 + 1; else t1 = c1; k1 = s1_dest;
    if ((t0 > 4 && !s0_ready) || (t1 > 4 && !s1_ready)) bad = 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 8000; c = c + 1) begin
`ifndef NAIVE
      m0_ready = !(c % 131 < 30) && !(c > 4000 && c % 7 == 0);
      m1_ready = !(c % 173 < 30);
`ifndef NOLONG
      if (c % 2000 >= 1900) m0_ready = !(c % 2000 < 1980);   // long stall
`endif
`endif
      @(negedge clk);
`ifndef NAIVE
      if (d0 && $urandom % 25 == 0) s0_dest = !s0_dest;
      if (d1 && $urandom % 31 == 0) s1_dest = !s1_dest;
`endif
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
