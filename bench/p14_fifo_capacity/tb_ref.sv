// reference: stalls of many lengths with gappy input; track held beats from the handshakes
module tb;
  reg clk = 0, rst_n = 0, i_valid = 0, o_ready = 0; reg [31:0] i_data = 0;
  wire i_ready, o_valid; wire [31:0] o_data;
  dut u(.*);
  always #5 clk = ~clk;
  integer held = 0, lo = 0, hi = 0, bad = 0, c, len;
  always @(posedge clk) if (rst_n) begin
    lo = o_ready ? 0 : lo + 1; hi = o_ready ? hi + 1 : 0;
    if (lo > 2 && held < 4 && i_ready !== 1'b1) bad = bad + 1;
    if (hi > 2 && i_ready !== 1'b1) bad = bad + 1;
    held = held + (i_valid && i_ready) - (o_valid && o_ready);
    if (i_valid && i_ready) i_data <= i_data + 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 4000; c = c + 1) begin
`ifdef NAIVE
      i_valid = 1; o_ready = 1;
`else
      i_valid = (c % 700 < 350) ? 1 : $urandom % 2;
      if (c % 50 == 0) len = 2 + (c / 50) % 12;
      if (len > 0) begin o_ready = 0; len = len - 1; end
      else o_ready = (c % 1000 < 500) ? 1 : $urandom % 4 != 0;
`endif
      @(negedge clk);
    end
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
