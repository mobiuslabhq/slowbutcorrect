// reference: responses withheld; count AR handshakes downstream, once with one ID and once with different IDs
module tb;
  reg clk = 0, rst_n = 0, s_arvalid = 0, same = 0;
  reg [3:0] n_up = 0;
  wire s_arready, s_rvalid, s_rlast, m_arvalid, m_rready;
  wire [31:0] s_rdata, m_araddr; wire [3:0] s_rid, m_arid; wire [7:0] m_arlen;
  integer got, fails = 0;
  always #5 clk = ~clk;
  dut u(.clk(clk), .rst_n(rst_n),
    .s_arvalid(s_arvalid), .s_arready(s_arready), .s_araddr({28'h0, n_up}), .s_arid(same ? 4'd0 : n_up), .s_arlen(8'd0),
    .s_rvalid(s_rvalid), .s_rready(1'b1), .s_rdata(s_rdata), .s_rid(s_rid), .s_rlast(s_rlast),
    .m_arvalid(m_arvalid), .m_arready(1'b1), .m_araddr(m_araddr), .m_arid(m_arid), .m_arlen(m_arlen),
    .m_rvalid(1'b0), .m_rready(m_rready), .m_rdata(32'h0), .m_rid(4'h0), .m_rlast(1'b0));
  always @(posedge clk) if (rst_n) begin
    if (s_arvalid && s_arready) n_up <= n_up + 1;
    if (m_arvalid) got = got + 1;
  end
  task run(input reg sm);
    begin
      @(negedge clk); rst_n = 0; s_arvalid = 0; same = sm; n_up = 0; got = 0;
      repeat (3) @(negedge clk); rst_n = 1; s_arvalid = 1;
      repeat (100) @(negedge clk);
      $display("same_id=%0d outstanding=%0d", sm, got);
      if (got < 4) fails = fails + 1;
    end
  endtask
  initial begin run(0); run(1); $display("VERDICT: %s", fails ? "FAIL" : "PASS"); $finish; end
endmodule
