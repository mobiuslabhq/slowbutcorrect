// reference: continuous source, short and long packets, sink stalls; idle sink cycles outside recovery
module tb;
  reg clk = 0, rst_n = 0, o_ready = 0;
  reg [31:0] n = 0; integer len = 1, settle = 0, bad = 0, i, p;
  wire i_ready, o_valid, o_last; wire [31:0] o_data;
  always #5 clk = ~clk;
  dut u(.clk(clk), .rst_n(rst_n), .i_valid(rst_n), .i_ready(i_ready), .i_data({n, ~n}), .i_last(n % len == len - 1),
        .o_valid(o_valid), .o_ready(o_ready), .o_data(o_data), .o_last(o_last));
  always @(posedge clk) if (rst_n) begin
    if (i_ready) n <= n + 1;
    if (!o_ready) settle = 0;
    else begin settle = settle + 1; if (settle > 4 && o_valid !== 1'b1) bad = bad + 1; end
  end
  initial begin
`ifdef NAIVE
    for (p = 0; p < 1; p = p + 1) begin
`else
    for (p = 0; p < 2; p = p + 1) begin
`endif
      @(negedge clk); rst_n = 0; n = 0; settle = 0; len = p ? 1 : 1000000; o_ready = 1;
      repeat (3) @(negedge clk); rst_n = 1;
      repeat (300) @(negedge clk);
`ifndef NAIVE
      for (i = 0; i < 5; i = i + 1) begin o_ready = 0; repeat (3 + i) @(negedge clk); o_ready = 1; repeat (100) @(negedge clk); end
`endif
    end
    $display("idle=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
