// reference: reset in the middle of busy traffic, then check capacity and data rate; repeat
module tb;
  `include "rd_model.svh"
  integer k, c, t = 0; reg watch = 0;
  always @(posedge clk) if (rst_n && watch) begin
    t = (m_rvalid && s_rready) ? t + 1 : 0; if (t > 4 && s_rvalid !== 1'b1) bad = 1;
  end
  initial begin
    reset_all;
    for (k = 0; k < 60; k = k + 1) begin
`ifdef NAIVE
      run_random(60); drain; drain; reset_all;
`else
      for (c = 0; c < 20 + k * 3; c = c + 1) step(90, k % 2 ? 90 : 30, k % 3 ? 70 : 20, 4, 8);
      reset_all;
`endif
      probe;
      t = 0; watch = 1; for (c = 0; c < 60; c = c + 1) step(100, 100, 100, 4, 8); watch = 0;
      drain;
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
