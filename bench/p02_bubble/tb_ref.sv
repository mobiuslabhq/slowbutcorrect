// reference: continuous source; count idle sink cycles outside the 4-cycle recovery window
module tb;
  reg clk = 0, rst_n = 0, s_rready = 0;
  reg [31:0] n = 0; integer len = 1, settle = 0, bad = 0, i, p;
  wire m_rready, s_rvalid, s_rlast; wire [31:0] s_rdata; wire [3:0] s_rid;
  always #5 clk = ~clk;
  dut u(.clk(clk), .rst_n(rst_n), .m_rvalid(rst_n), .m_rready(m_rready), .m_rdata(n), .m_rid(4'd0),
        .m_rlast(n % len == len - 1), .s_rvalid(s_rvalid), .s_rready(s_rready), .s_rdata(s_rdata), .s_rid(s_rid), .s_rlast(s_rlast));
  always @(posedge clk) if (rst_n) begin
    if (m_rready) n <= n + 1;
    if (!s_rready) settle = 0;
    else begin settle = settle + 1; if (settle > 4 && s_rvalid !== 1'b1) bad = bad + 1; end
  end
  initial begin
    for (p = 0; p < 2; p = p + 1) begin
      @(negedge clk); rst_n = 0; n = 0; settle = 0; len = p ? 16 : 1; s_rready = 1;
      repeat (3) @(negedge clk); rst_n = 1;
      repeat (300) @(negedge clk);
      for (i = 0; i < 5; i = i + 1) begin s_rready = 0; repeat (3 + i) @(negedge clk); s_rready = 1; repeat (100) @(negedge clk); end
`ifndef NOLONG
      s_rready = 0; repeat (80) @(negedge clk); s_rready = 1; repeat (100) @(negedge clk);   // long stall
`endif
    end
    $display("idle=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
