// reference: unequal and changing lengths, several ready patterns; track the beat difference
module tb;
  reg clk = 0, rst_n = 0, m_arready = 1; reg [7:0] s0_arlen = 0, s1_arlen = 0;
  wire s0_arvalid = rst_n; wire s1_arvalid = rst_n;
  wire s0_arready, s1_arready, m_arvalid, m_arsrc; wire [7:0] m_arlen;
  dut u(.*);
  always #5 clk = ~clk;
  integer diff, lo, hi, bad = 0, sc, rp, c, l0, l1;
  reg d0 = 0, d1 = 0;
  always @(posedge clk) if (rst_n) begin
    if (s0_arready) begin diff = diff + s0_arlen + 1; d0 = 1; end
    if (s1_arready) begin diff = diff - s1_arlen - 1; d1 = 1; end
    if (diff < lo) lo = diff; if (diff > hi) hi = diff; if (hi - lo > 32) bad = 1;
  end
  task lens; begin
    case (sc) 0: begin l0 = 0; l1 = 0; end 1: begin l0 = 0; l1 = 15; end 2: begin l0 = 15; l1 = 0; end
      3: begin l0 = 11; l1 = 3; end 4: begin l0 = 15; l1 = 15; end default: begin l0 = $urandom % 16; l1 = $urandom % 16; end endcase
  end endtask
  initial begin
`ifdef NAIVE
    for (sc = 0; sc < 1; sc = sc + 1) for (rp = 0; rp < 1; rp = rp + 1) begin
`else
    for (sc = 0; sc < 7; sc = sc + 1) for (rp = 0; rp < 3; rp = rp + 1) begin
`endif
      @(negedge clk); rst_n = 0; diff = 0; lo = 0; hi = 0; d0 = 0; d1 = 0; lens; s0_arlen = l0; s1_arlen = l1;
      repeat (3) @(negedge clk); rst_n = 1;
      for (c = 0; c < 600; c = c + 1) begin
        m_arready = rp == 0 ? 1 : rp == 1 ? ($urandom % 2) : (c % 23 == 0);
        @(negedge clk);
        if (d0) begin lens; s0_arlen = l0; d0 = 0; end
        if (d1) begin lens; s1_arlen = l1; d1 = 0; end
      end
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
