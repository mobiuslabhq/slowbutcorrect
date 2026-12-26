// reference: AW and W run independently; B and ready back-pressure; capacity probe
module tb;
  reg clk = 0, rst_n = 0, s_awvalid = 0, m_awready = 1, s_wvalid = 0, s_wlast = 0, m_wready = 1, m_bvalid = 0, s_bready = 1;
  reg [7:0] s_awlen = 0; reg [31:0] s_wdata = 0;
  wire s_awready, m_awvalid, s_wready, m_wvalid, m_wlast, m_bready, s_bvalid; wire [7:0] m_awlen; wire [31:0] m_wdata;
  dut u(.*);
  always #5 clk = ~clk;
  integer na = 0, nl = 0, nb = 0, up_aw = 0, up_w = 0, left = 0, settle = 0, bad = 0, c, k;
  reg awd = 0, wd = 0, bd = 0;
  always @(posedge clk) if (rst_n) begin
    if (m_awvalid && m_awready) na = na + 1;
    if (m_wvalid && m_wready && m_wlast) nl = nl + 1;
    if (m_bvalid && m_bready) begin nb = nb + 1; bd = 1; end
    if (s_awvalid && s_awready) begin awd = 1; up_aw = up_aw + 1; end
    if (s_wvalid && s_wready) begin wd = 1; left = left - 1; if (s_wlast) up_w = up_w + 1; end
    if (!(s_wvalid && m_wready)) settle = 0; else begin settle = settle + 1; if (settle > 4 && m_wvalid !== 1'b1) bad = 1; end
  end
  task step(input integer aw, input integer w, input integer wr, input integer ans, input integer br);
    begin
      @(negedge clk);
      if (!s_awvalid || awd) begin awd = 0; s_awvalid = ($urandom % 100) < aw && up_aw - nb < 12; s_awlen = $urandom % 4; end
      if (!s_wvalid || wd) begin
        wd = 0; if (left == 0) left = 1 + $urandom % 6;
        s_wvalid = ($urandom % 100) < w && up_w - nb < 12; s_wlast = left == 1; s_wdata = $urandom;
      end
      if (bd) begin m_bvalid = 0; bd = 0; end
      if (!m_bvalid && nb < na && nb < nl && ($urandom % 100) < ans) m_bvalid = 1;
      m_wready = ($urandom % 100) < wr; s_bready = ($urandom % 100) < br;
    end
  endtask
  task naive_step(input integer ans);
    begin
      step(100, 0, 100, ans, 100);
      if (!s_wvalid || wd) begin wd = 0; if (left == 0) left = 2; s_wvalid = na > up_w && up_w - nb < 12; s_wlast = left == 1; end
    end
  endtask
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (k = 0; k < 30; k = k + 1) begin
`ifdef NAIVE
      for (c = 0; c < 200; c = c + 1) naive_step(100);
      for (c = 0; c < 80; c = c + 1) step(0, 100, 100, 100, 100);
`else
      for (c = 0; c < 100; c = c + 1) step(k % 2 ? 20 : 90, k % 2 ? 100 : 60, k % 3 ? 100 : 80, 60, k % 4 == 0 ? 100 : 60);
      for (c = 0; c < 60; c = c + 1) step(70, 100, 100, 100, 100);
      for (c = 0; c < 8; c = c + 1) step(70, 100, 0, 60, 100);       // short W stall: random ready at 80% rarely makes one
`ifndef NOLONG
      for (c = 0; c < 80; c = c + 1) step(70, 100, 0, 60, 100);      // long W stall
      for (c = 0; c < 80; c = c + 1) step(70, 100, 100, 100, 0);     // long B stall
`endif
`endif
      for (c = 0; c < 200; c = c + 1) step(0, 100, 100, 100, 100);   // complete everything
      for (c = 0; c < 40; c = c + 1) step(100, 100, 100, 0, 100);    // capacity probe
      if (na - nb < 4) bad = 1;
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
