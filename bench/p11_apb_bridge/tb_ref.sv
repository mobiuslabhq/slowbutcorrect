// reference: pauses, wait states, scattered addresses; psel must stay high; APB access must be held
module tb;
  reg clk = 0, rst_n = 0, s_arvalid = 0, pready = 0; reg [31:0] s_araddr = 0;
  wire s_arready, psel, penable; wire [31:0] paddr;
  dut u(.*);
  always #5 clk = ~clk;
  integer t = 0, bad = 0, c;
  reg sd = 0, hold = 0; reg [31:0] ha;
  always @(posedge clk) if (rst_n) begin
    if (s_arvalid && s_arready) sd = 1;
    t = s_arvalid ? t + 1 : 0; if (t > 4 && psel !== 1'b1) bad = 1;
    if (hold && !(psel && penable && paddr == ha)) bad = 1;
    hold = psel && penable && !pready; ha = paddr;
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 5000; c = c + 1) begin
      if (!s_arvalid || sd) begin
        sd = 0;
`ifdef NAIVE
        s_arvalid = 1; s_araddr = c * 4 % 4096;
`else
        s_arvalid = !(c % 301 < 12); s_araddr = $urandom;
`endif
      end
`ifdef NAIVE
      pready = 1;
`else
      pready = (c % 500 < 250) ? 1 : ($urandom % 3 == 0);
`ifndef NOLONG
      if (c % 1000 < 80) pready = 0;   // long wait state
`endif
`endif
      @(negedge clk);
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
