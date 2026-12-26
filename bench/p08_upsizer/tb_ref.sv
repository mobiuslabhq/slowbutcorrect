// reference: continuous source, all alignments and lengths, sink stalls
module tb;
  reg clk = 0, rst_n = 0, s_addr2 = 0, s_last = 0, m_ready = 1; reg [31:0] s_data = 0;
  wire s_valid = rst_n;
  wire s_ready, m_valid, m_last; wire [63:0] m_data; wire [7:0] m_strb;
  dut u(.*);
  always #5 clk = ~clk;
  integer left = 0, settle = 0, bad = 0, c;
  reg sd = 1, first;
  always @(posedge clk) if (rst_n) begin
    if (s_valid && s_ready) sd = 1;
    if (!m_ready) settle = 0; else begin settle = settle + 1; if (settle > 4 && s_ready !== 1'b1) bad = 1; end
  end
  task next; begin
    if (left == 0) begin
      first = 1;
`ifdef NAIVE
      left = 2 + 2 * ($urandom % 3); s_addr2 = 0;
`else
      left = 1 + $urandom % 9; s_addr2 = $urandom % 2;
`endif
    end else first = 0;
    s_last = left == 1; left = left - 1; s_data = $urandom;
    if (!first) s_addr2 = 0;
  end endtask
  initial begin
    next; repeat (3) @(negedge clk); rst_n = 1; sd = 0;
    for (c = 0; c < 6000; c = c + 1) begin
`ifdef NAIVE
      m_ready = 1;
`else
      m_ready = (c % 97 > 8) && !(c % 211 < 3);
`endif
      @(negedge clk);
      if (sd) begin sd = 0; next; end
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
