// reference: random, repeated and sequential addresses with gaps; r_ready always high
module tb;
  reg clk = 0, rst_n = 0, ar_valid = 0, r_ready = 1; reg [15:0] ar_addr = 0;
  wire ar_ready, r_valid; wire [31:0] r_data;
  dut u(.*);
  always #5 clk = ~clk;
  integer t = 0, bad = 0, c, k, wr = 0, rd = 0; integer due [0:4095];
  always @(posedge clk) if (rst_n) begin
    t = t + 1;
    if (ar_valid && ar_ready !== 1'b1) bad = bad + 1;
    if (rd < wr && t > due[rd % 4096] && r_valid !== 1'b1) bad = bad + 1;
    if (ar_valid && ar_ready) begin due[wr % 4096] = t + 2; wr = wr + 1; end
    if (r_valid && r_ready) rd = rd + 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 6000; c = c + 1) begin
`ifdef NAIVE
      ar_valid = 1; ar_addr = (c * 4) % 256;
`else
      k = c / 1000;
      ar_valid = $urandom % 4 != 0;
      ar_addr = k == 0 ? c * 4 : k == 1 ? $urandom : k == 2 ? ($urandom % 4) * 4 : k == 3 ? 16'hEFF0 + (c % 64) * 1 : $urandom % 16;
`endif
      @(negedge clk);
    end
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
