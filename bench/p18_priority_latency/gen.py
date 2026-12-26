"""p18 DUT variants (urgent-port latency in a 2-input arbiter)."""
import os
HEAD = """module dut(input clk, input rst_n,
  input h_valid, output h_ready, input [31:0] h_data,
  input l_valid, output l_ready, input [31:0] l_data,
  output o_valid, input o_ready, output [31:0] o_data, output o_src);
  reg v, s; reg [31:0] d;
  wire load = !v || o_ready;
"""
def arb(hcond, extra=""):  # registered output; the source is chosen when the stage loads
    return extra + f"""  wire gh = load && h_valid && ({hcond}), gl = load && !gh && l_valid;
  assign h_ready = gh, l_ready = gl, o_valid = v, o_data = d, o_src = s;
  always @(posedge clk or negedge rst_n)
    if (!rst_n) v <= 0;
    else if (load) begin v <= gh || gl; d <= gh ? h_data : l_data; s <= gh; end
"""
UPD = "  always @(posedge clk or negedge rst_n) if (!rst_n) {} else begin {} end\n"
V = {
  "good_strict": arb("1'b1"),
  "good_rr": arb("!(lastw && l_valid)", "  reg lastw;\n" + UPD.format("lastw <= 0;", "if (h_ready) lastw <= 1; else if (l_ready) lastw <= 0;")),
  # strict, but a long-waiting low request gets one slot
  "good_aging": arb("age < 8", "  reg [3:0] age;\n" + UPD.format("age <= 0;", "if (l_ready || !l_valid) age <= 0; else if (load && age < 8) age <= age + 1;")),
  # low port keeps up to 4 consecutive grants once it wins
  "bad_lock4": arb("run == 0", "  reg [2:0] run;\n" + UPD.format("run <= 0;", "if (l_ready && run < 3 && l_valid) run <= run + 1; else if (!l_ready && load) run <= 0; else if (run == 3 && load) run <= 0;")),
  # the grant sticks to the current low stream until it pauses
  "bad_sticky": arb("!lk", "  reg lk;\n" + UPD.format("lk <= 0;", "if (load) lk <= l_ready;")),
  # after each urgent grant the urgent port cools down for 3 cycles
  "bad_cooldown": arb("cd == 0", "  reg [1:0] cd;\n" + UPD.format("cd <= 0;", "if (h_ready) cd <= 3; else if (cd != 0) cd <= cd - 1;")),
  # urgent port blocked during every 16-cycle refresh window of 4 cycles
  "bad_window": arb("tc[3:2] != 2'b11", "  reg [3:0] tc;\n" + UPD.format("tc <= 0;", "tc <= tc + 1;")),
}
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duts"); os.makedirs(D, exist_ok=True)
for n, b in V.items(): open(os.path.join(D, n + ".v"), "w").write(HEAD + b + "endmodule\n")
