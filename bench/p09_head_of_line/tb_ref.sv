// reference: park two reads on chosen IDs, then stream every other ID
module tb;
  `include "rd_model.svh"
  integer sc, c, a, b, wait_c, sa, sb;
  always @(posedge clk) if (rst_n && sc >= 0) begin
    if (s_arvalid && !s_arready) begin wait_c = wait_c + 1; if (wait_c > 16) bad = 1; end else wait_c = 0;
  end
  // park a read: keep it in the queue but never answer it
  task park(input integer id);
    integer n, k; begin
      @(negedge clk); s_arvalid = 1; s_arid = id; s_arlen = 0; ar_done = 0;
      for (n = 0; n < 40 && !ar_done; n = n + 1) @(negedge clk);
      if (!ar_done) bad = 1;
      s_arvalid = 0; ar_done = 0; repeat (6) @(negedge clk);
      for (k = 0; k < 64; k = k + 1) if (used[k] && qid[k] == id) begin used[k] = 0; pending = pending - 1; end
    end
  endtask
  initial begin
    sc = -1;
`ifdef NAIVE
    for (sc = 0; sc < 1; sc = sc + 1) begin
      reset_all; wait_c = 0;
      for (c = 0; c < 800; c = c + 1) step(60, 100, 100, 16, 1);
    end
`else
    for (a = 0; a < 6; a = a + 1) begin
      case (a) 0: begin sa = 0; sb = 1; end 1: begin sa = 5; sb = 5; end 2: begin sa = 3; sb = 12; end
        3: begin sa = 15; sb = 14; end 4: begin sa = 2; sb = 6; end default: begin sa = 9; sb = 0; end endcase
      sc = -1; reset_all; park(sa); park(sb); wait_c = 0; sc = a;
      for (c = 0; c < 500; c = c + 1) begin
        step(90, 100, 100, 16, 1);
        while (s_arvalid && (s_arid == sa || s_arid == sb)) s_arid = s_arid + 1;
      end
    end
`endif
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
