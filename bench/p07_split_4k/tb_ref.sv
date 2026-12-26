// reference: boundary-crossing addresses of every shape, slow and long-stalled read data
module tb;
  reg clk = 0, rst_n = 0, s_arvalid = 0, m_arready = 1, m_rvalid = 0, m_rlast = 0;
  reg [31:0] s_araddr = 0; reg [7:0] s_arlen = 0;
  wire s_arready, m_arvalid; wire [31:0] m_araddr; wire [7:0] m_arlen;
  dut u(.*);
  always #5 clk = ~clk;
  integer q [0:1023]; integer wr = 0, rd = 0, left = -1, wait_c = 0, bad = 0, c, k, room;
  reg sd = 0;
  always @(posedge clk) if (rst_n) begin
    if (s_arvalid && s_arready) sd = 1;
    if (m_arvalid && m_arready) begin q[wr % 1024] = m_arlen; wr = wr + 1; end
    if (m_rvalid) begin if (left == 0) begin rd = rd + 1; left = -1; end else left = left - 1; end
    if (s_arvalid && !m_arvalid) wait_c = wait_c + 1; else wait_c = 0;
    if (wait_c > 4) bad = 1;
  end
  task step(input integer rrate, input integer ar);
    begin
      @(negedge clk);
      if (!s_arvalid || sd) begin
        sd = 0; s_arvalid = ($urandom % 100) < 80 && wr - rd < 40;
`ifdef NAIVE
        s_arlen = $urandom % 4; s_araddr = 32'h1000 + ($urandom % 64) * 16;
`else
        s_arlen = $urandom % 16; room = 1 + $urandom % 20;
        s_araddr = (1 + $urandom % 200) * 4096 + 4096 - room * 4;
`endif
      end
      m_arready = ($urandom % 100) < ar;
      if (left < 0 && rd < wr) left = q[rd % 1024];
      m_rvalid = left >= 0 && ($urandom % 100) < rrate; m_rlast = m_rvalid && left == 0;
    end
  endtask
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (k = 0; k < 20; k = k + 1) begin
      for (c = 0; c < 60; c = c + 1) step(90, 100);
      for (c = 0; c < 60; c = c + 1) step(0, 100);    // no read data
      for (c = 0; c < 60; c = c + 1) step(50, 60);
      for (c = 0; c < 200; c = c + 1) step(100, 100);
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
