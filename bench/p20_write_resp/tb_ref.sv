// reference: AW-first, W-first, same-cycle and sparse writes; short B stalls
module tb;
  reg clk = 0, rst_n = 0, aw_valid = 0, w_valid = 0, b_ready = 1; reg [15:0] aw_addr = 0; reg [31:0] w_data = 0;
  wire aw_ready, w_ready, b_valid;
  dut u(.*);
  always #5 clk = ~clk;
  integer t = 0, bad = 0, c, na = 0, nw = 0, nb = 0, lastb = 0, lastlow = -100, hi = 0, st, mode;
  integer ta [0:8191]; integer tw [0:8191];
  always @(posedge clk) if (rst_n) begin
    t = t + 1;
    hi = b_ready ? hi + 1 : 0; if (!b_ready) lastlow = t;
    if (hi > 16 && ((aw_valid && aw_ready !== 1'b1) || (w_valid && w_ready !== 1'b1))) bad = bad + 1;
    if (nb < na && nb < nw) begin
      st = ta[nb]; if (tw[nb] > st) st = tw[nb]; if (lastb > st) st = lastb;
      if (lastlow < st && t > st + 2 && b_valid !== 1'b1) bad = bad + 1;
    end
    if (aw_valid && aw_ready) begin ta[na] = t; na = na + 1; end
    if (w_valid && w_ready) begin tw[nw] = t; nw = nw + 1; end
    if (b_valid && b_ready) begin nb = nb + 1; lastb = t; end
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 8000; c = c + 1) begin
`ifdef NAIVE
      aw_valid = 1; w_valid = 1;
`else
      mode = (c / 500) % 4;   // 0 AW leads, 1 W leads, 2 together, 3 sparse
      if (!aw_valid || aw_ready) aw_valid = na - nw < 4 && (mode == 0 ? 1 : mode == 1 ? $urandom % 3 == 0 : mode == 2 ? c % 3 != 0 : $urandom % 13 == 0);
      if (!w_valid || w_ready) w_valid = nw - na < 4 && (mode == 1 ? 1 : mode == 0 ? $urandom % 3 == 0 : mode == 2 ? c % 3 != 0 : $urandom % 13 == 0);
      b_ready = c % 250 > 5;
`endif
      aw_addr = $urandom; w_data = $urandom;
      @(negedge clk);
    end
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
