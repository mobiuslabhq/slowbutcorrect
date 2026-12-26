// reference: tens of thousands of beats, mixed burst lengths, regular short stalls
module tb;
  reg clk = 0, rst_n = 0, s_rready = 1; reg [31:0] n = 0; integer len = 1, left = 1, t = 0, bad = 0, c;
  wire m_rvalid = rst_n; wire [31:0] m_rdata = n; wire [3:0] m_rid = 0; wire m_rlast = left == 1;
  wire m_rready, s_rvalid, s_rlast; wire [31:0] s_rdata; wire [3:0] s_rid;
  dut u(.*);
  always #5 clk = ~clk;
  reg took = 0;
  always @(posedge clk) if (rst_n) begin
    if (m_rvalid && m_rready) took = 1;
    t = s_rready ? t + 1 : 0; if (t > 4 && s_rvalid !== 1'b1) bad = 1;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
`ifdef NAIVE
    for (c = 0; c < 400; c = c + 1) begin
`else
    for (c = 0; c < 40000; c = c + 1) begin
      s_rready = c % 47 >= 3;
`endif
      @(negedge clk);
      if (took) begin took = 0; n = n + 1; if (left == 1) left = 1 + $urandom % 16; else left = left - 1; end
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
