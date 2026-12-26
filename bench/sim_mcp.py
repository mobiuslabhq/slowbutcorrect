"""Minimal stdio MCP server with one tool, `simulate`: compiles and runs SystemVerilog sources the
model passes as text. The model gets a simulator but no filesystem, so hidden DUTs stay hidden."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade

BUDGET = int(os.environ.get("SIM_BUDGET", "20"))
TOOL = {"name": "simulate",
        "description": "Compile with Icarus Verilog (-g2012) and run. Pass every source file as text "
                       "(your testbench plus any DUT models you wrote). Returns the simulator output.",
        "inputSchema": {"type": "object", "required": ["sources"], "properties": {
            "sources": {"type": "array", "items": {"type": "string"}, "description": "SystemVerilog file contents"},
            "top": {"type": "string", "description": "top module, default tb"}}}}
calls = 0

def simulate(args):
    global calls
    calls += 1
    if calls > BUDGET: return f"simulation budget of {BUDGET} runs used up; give your final answer now"
    srcs = args.get("sources") or []
    if any(grade.FORBIDDEN.search(s) for s in srcs): return "refused: file I/O, $system, `include, token pasting and DPI are not allowed"
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, s in enumerate(srcs):
            paths.append(os.path.join(d, f"f{i}.sv")); open(paths[-1], "w", encoding="utf-8").write(s)
        verdict, log = grade.simulate(paths, tops=(args.get("top") or "tb",))
    return (f"[run {calls}/{BUDGET}] result={verdict}\n" + log)[:6000]

def reply(i, result): sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": i, "result": result}) + "\n"); sys.stdout.flush()

for line in sys.stdin:
    try: m = json.loads(line)
    except ValueError: continue
    meth, i = m.get("method"), m.get("id")
    if i is None: continue  # notifications
    if meth == "initialize":
        reply(i, {"protocolVersion": m["params"].get("protocolVersion", "2024-11-05"),
                  "capabilities": {"tools": {}}, "serverInfo": {"name": "sim", "version": "1"}})
    elif meth == "tools/list": reply(i, {"tools": [TOOL]})
    elif meth == "tools/call":
        try: text, err = simulate(m["params"].get("arguments") or {}), False
        except Exception as e: text, err = f"error: {e}", True
        reply(i, {"content": [{"type": "text", "text": text}], "isError": err})
    else: sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": i, "error": {"code": -32601, "message": "unknown"}}) + "\n"); sys.stdout.flush()
