// reference: saturating l with h requests at every phase; h waits counted while o_ready is high
module tb;
  reg clk = 0, rst_n = 0, h_valid = 0, l_valid = 0, o_ready = 1; reg [31:0] h_data = 0, l_data = 0;
  wire h_ready, l_ready, o_valid, o_src; wire [31:0] o_data;
  dut u(.*);
  always #5 clk = ~clk;
  integer wt = 0, bad = 0, c;
  always @(posedge clk) if (rst_n) begin
    wt = (o_ready && h_valid && h_ready !== 1'b1) ? wt + 1 : 0;
    if (wt > 2) bad = bad + 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 5000; c = c + 1) begin
`ifdef NAIVE
      if (!h_valid || h_ready) h_valid = c % 2; l_valid = 0;
`else
      if (!h_valid || h_ready) h_valid = (c % 1000 < 500) ? $urandom % 7 == 0 : (c / 7) % 3 != 0;
      if (!l_valid || l_ready) l_valid = (c % 300 < 280);
      o_ready = c % 400 > 20;
`endif
      @(negedge clk);
    end
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
