// reference: random reads/writes, back-to-back and idle, read-after-write to the same address
module tb;
  reg clk = 0, rst_n = 0, psel = 0, penable = 0, pwrite = 0; reg [7:0] paddr = 0; reg [31:0] pwdata = 0;
  wire [31:0] prdata; wire pready;
  dut u(.*);
  always #5 clk = ~clk;
  integer bad = 0, c; reg rdy; reg [7:0] last = 0;
  always @(posedge clk) if (rst_n && psel && penable && pready !== 1'b1) bad = bad + 1;
  task xfer(input w, input [7:0] a);
    begin
      psel = 1; penable = 0; pwrite = w; paddr = a; pwdata = $urandom; @(negedge clk);
      penable = 1; rdy = 0;
      while (!rdy) begin @(posedge clk); rdy = pready === 1'b1; @(negedge clk); end
      penable = 0; last = a;
    end
  endtask
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 3000; c = c + 1) begin
`ifdef NAIVE
      xfer(0, (c * 4) % 64); psel = 0; @(negedge clk);
`else
      if (c % 5 == 0) xfer(0, last); else xfer($urandom % 2, $urandom);
      if ($urandom % 3 == 0) begin psel = 0; @(negedge clk); end
`endif
    end
    $display("bad=%0d", bad); $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
