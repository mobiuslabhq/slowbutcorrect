"""Which p02 circuits does a purely random back-pressure checker get wrong?  python experiments/random_backpressure.py
No model involved. Same checker, 100 000 cycles; only the ready pattern changes."""
import os, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bench"))
import grade

def tb(ready, bursts):
    return f"""module tb;
  reg clk = 0, rst_n = 0, s_rready = 1; reg [31:0] n = 0; integer settle = 0, bad = 0, c, held = 0;
  wire m_rready, s_rvalid, s_rlast; wire [31:0] s_rdata; wire [3:0] s_rid;
  always #5 clk = ~clk;
  dut u(.clk(clk), .rst_n(rst_n), .m_rvalid(rst_n), .m_rready(m_rready), .m_rdata(n), .m_rid(4'd0), .m_rlast(n % 4 == 3),
        .s_rvalid(s_rvalid), .s_rready(s_rready), .s_rdata(s_rdata), .s_rid(s_rid), .s_rlast(s_rlast));
  always @(posedge clk) if (rst_n) begin
    if (m_rready) n <= n + 1;
    if (!s_rready) settle = 0; else begin settle = settle + 1; if (settle > 4 && s_rvalid !== 1'b1) bad = 1; end
  end
  initial begin
    repeat (3) @(negedge clk); rst_n = 1;
    for (c = 0; c < 100000; c = c + 1) begin   // 700 random cycles, then 300 ready cycles to measure the rate
      if (c % 1000 < 700) begin
        if (held > 0) held = held - 1; else if ({int(bursts)} && $urandom % 200 == 0) held = 80;
        s_rready = held == 0 && ($urandom % 100) < {ready};
      end else s_rready = 1;
      @(negedge clk);
    end
    $display("VERDICT: %s", bad ? "FAIL" : "PASS"); $finish;
  end
endmodule
"""

def run(arg):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.sv"); open(p, "w").write(tb(*arg))
        return [n for n, _, k in grade.grade("p02_bubble", p) if k != "ok"]

def expected(r, n):
    """mean cycles before n not-ready cycles in a row, ready with probability r each cycle"""
    q = 1 - r
    return (1 - q ** n) / (r * q ** n)

cases = [(r, b) for b in (False, True) for r in (80, 50, 25, 10)]
with ThreadPoolExecutor(os.cpu_count()) as ex: wrong = list(ex.map(run, cases))
print("| Ready probability | 80-cycle stalls added | Mean wait for 4 / 40 stalled cycles in a row | Circuits judged wrongly |\n|---|---|---|---|")
for (r, b), w in zip(cases, wrong):
    print(f"| {r}% | {'yes' if b else 'no'} | {expected(r / 100, 4):,.0f} / {expected(r / 100, 40):.1e} cycles | {', '.join(w) or 'none'} |")
