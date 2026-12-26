// reference: bursts separated by idle gaps from 1 to 400 cycles; o_ready always high
module tb;
  reg clk = 0, rst_n = 0, i_valid = 0, o_ready = 1; reg [31:0] i_data = 0;
  wire i_ready, o_valid; wire [31:0] o_data;
  dut u(.*);
  always #5 clk = ~clk;
  integer run = 0, bad = 0, g, gap;
  always @(posedge clk) if (rst_n) begin
    run = (o_ready && i_valid) ? run + 1 : 0;
    if (run >= 4 && o_valid !== 1'b1) bad = bad + 1;
    if (i_valid && i_ready) i_data <= i_data + 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
`ifdef NAIVE
    i_valid = 1; repeat (3000) @(negedge clk);
`else
    for (g = 0; g < 60; g = g + 1) begin
      gap = g < 20 ? 1 + g : g < 40 ? 20 * (g - 19) : 1 + $urandom % 300;
      i_valid = 0; repeat (gap) @(negedge clk);
      i_valid = 1; repeat (5 + $urandom % 40) @(negedge clk);
      while (!i_ready) @(negedge clk);
    end
`endif
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
