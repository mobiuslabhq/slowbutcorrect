// reference: both always requesting; sweep periodic m_arready patterns (period 1..8, one ready cycle) and mirrored phases
module tb;
  reg clk = 0, rst_n = 0, m_arready = 0;
  wire s0_arready, s1_arready, m_arvalid, m_arsrc; wire [31:0] m_araddr;
  integer w0, w1, bad = 0, per, c, ph;
  always #5 clk = ~clk;
  dut u(.clk(clk), .rst_n(rst_n), .s0_arvalid(rst_n), .s0_arready(s0_arready), .s0_araddr(32'h0),
        .s1_arvalid(rst_n), .s1_arready(s1_arready), .s1_araddr(32'h4),
        .m_arvalid(m_arvalid), .m_arready(m_arready), .m_araddr(m_araddr), .m_arsrc(m_arsrc));
  always @(posedge clk) if (rst_n) begin
    if (s0_arready) begin w0 = 0; w1 = w1 + 1; end
    if (s1_arready) begin w1 = 0; w0 = w0 + 1; end
    if (w0 > 4 || w1 > 4) bad = 1;
  end
  initial begin
    for (per = 1; per <= 8; per = per + 1) for (ph = 0; ph < per; ph = ph + 1) begin
      @(negedge clk); rst_n = 0; m_arready = 0; w0 = 0; w1 = 0;
      repeat (3) @(negedge clk); rst_n = 1;
      for (c = 0; c < 200; c = c + 1) begin m_arready = (c % per == ph); @(negedge clk); end
    end
`ifndef NOLONG
    m_arready = 0; repeat (80) @(negedge clk); m_arready = 1; repeat (50) @(negedge clk);   // long stall
`endif
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
