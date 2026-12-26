// reference: random interleaved traffic, then drain and probe capacity; repeat
module tb;
  `include "rd_model.svh"
  integer k, i;
  initial begin
    reset_all;
    for (k = 0; k < 40; k = k + 1) begin
`ifdef NAIVE
      for (i = 0; i < 5; i = i + 1) begin fill(4, 1); drain; end
`else
      run_random(150);
`ifndef NOLONG
      for (i = 0; i < 80; i = i + 1) step(70, 100, 0, 4, 4);   // long R stall
`endif
`endif
      drain; probe;
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
