# SlowButCorrect

**Can an AI-written testbench catch hardware that returns the right data, only too slowly?**

Functional checks ask "is the data right?". These circuits always say yes. Each one is a small AXI, APB or
valid/ready block with a written performance requirement, and some versions of it quietly break that
requirement: half the bandwidth after a stall, one requester starved, a credit lost now and then.

A solver gets only `spec.md` and writes a SystemVerilog testbench. Icarus Verilog runs that testbench
against hidden circuits. Every slow circuit must FAIL, and every compliant circuit, built in several
different ways, must PASS. No model judges anything.

    clk       _|‾|_|‾|_|‾|_|‾|_|‾|_|‾|_
    m_rvalid  ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾   source always has data
    s_rready  ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾   sink always ready
    good      [D0 ][D1 ][D2 ][D3 ][D4 ]    one beat per cycle
    bad_half  [D0 ]     [D1 ]     [D2 ]    same data, same order, half the bandwidth

## Status

**Early prototype.** The circuits and the grader are tested. The model scores are thin: single runs from early
December, and 18 new runs of one model. Read [RESULTS.md](RESULTS.md) before quoting a number.

- 20 problems, 177 circuits: 163 core circuits and 14 circuits in 7 stall pairs.
- What the first runs suggest: models **rarely miss** these slow circuits, and **more often reject correct ones**.
- Do they miss slowdowns that appear only after a **long stall**? One problem hinted at it, and the stall pairs were
  built to test it. **The hint did not hold for `opus`:** it caught the long-stall bug in all 19 usable pairs.
  Other models have not been run on the pairs.

## The stall pairs

A stall pair is the same defect twice. In `bad_short_*` it wakes up after 4 stalled cycles in a row, in
`bad_long_*` after 40. Everything else is identical, so a checker that catches the first and misses the
second missed it because of the stall length and nothing else.

The trap is ordinary: many testbenches model back-pressure by drawing `ready` at random each cycle, and
random draws almost never produce a long stall. The same checker on `p02`, 100,000 cycles
(`python experiments/random_backpressure.py`):

| Ready probability | Long stalls added on purpose | Mean wait for 40 stalled cycles in a row | Result |
|---|---|---|---|
| 80% | no | 10^28 cycles | misses `bad_long_rstall` |
| 50% | no | 2 x 10^12 cycles | misses `bad_long_rstall` |
| 25% | no | 400,000 cycles | misses `bad_long_rstall` |
| 10% | no | 670 cycles | all 10 circuits right |
| 80%, 50%, 25%, 10% | yes | | all 10 circuits right |

This shows how the trap works. In 16 graded runs, `opus` did not fall into it: its testbenches add long stalls on purpose.

## Problems

| | Requirement | Stall pairs |
|---|---|---|
| p01_outstanding | 4 reads outstanding, whatever their IDs | |
| p02_bubble | one read beat per cycle, quick recovery after back-pressure | 1 |
| p03_starve | bounded waiting in an arbiter, any ready pattern | 1 |
| p04_credit_leak | read capacity never degrades | 1 |
| p05_write_bubble | write throughput for any AW/W/B order | 2 |
| p06_beat_debt | arbiter share counted in beats | |
| p07_split_4k | splitting at 4 KB never waits for read data | |
| p08_upsizer | 32-to-64 packing at full rate, any alignment | |
| p09_head_of_line | a stuck read does not block other IDs | |
| p10_crossbar | independent paths in a 2x2 switch | 1 |
| p11_apb_bridge | back-to-back APB transfers | 1 |
| p12_long_run | no slowdown over a long run | |
| p13_reset_recovery | full speed after a reset in mid-transfer | |
| p14_fifo_capacity | holds 4 beats, recovers in 2 cycles | |
| p15_apb_zero_wait | register slave never waits | |
| p16_downsizer | 64-to-32 splitting at full rate | |
| p17_addr_latency | read latency of 2 or less for every address | |
| p18_priority_latency | urgent port waits 2 cycles at most | |
| p19_wakeup | full rate within 4 cycles after any idle time | |
| p20_write_resp | write response within 2 cycles, any AW/W order | |

The protocol ideas come from the public AMBA AXI and APB specifications and common design practice. The
numbers (4 reads, 4 cycles, 40 stalled cycles) are choices made here, not values from any specification.

## Run it

Needs Python 3.9 or newer and Icarus Verilog 12. No Python packages.

    python check.py                                     # builds all circuits, runs every self-test, about 2 minutes
    python bench/grade.py p02_bubble my_testbench.sv    # grades one testbench
    python bench/solve.py --plan --trials 3 claude/opus # counts the model calls a run would make
    python bench/solve.py --trials 3 claude/opus        # makes them (costs usage)
    python bench/solve.py --regrade runs                # grades saved replies again, no model calls

For every problem `check.py` checks that:

- the reference checker is right on every circuit;
- a checker that always says PASS, or always FAIL, does not solve it;
- plain back-to-back traffic does not solve it (p04 and later);
- under the reference traffic, no circuit withdraws VALID or changes its payload while waiting (all but p01 and p15);
- in problems with stall pairs, removing only the long stalls from the reference makes it miss exactly the
  `bad_long_*` circuits and still catch everything else.

## Limits

- **Small blocks.** Hand-sized circuits on subsets of the bus signals. Nothing here says how a model does on a real SoC.
- **One author's reading.** Each problem has one reference checker, and no independent engineer has reviewed the circuits yet.
- **Wording matters.** One requirement (p07) was unclear and probably cost models points. It has been reworded since.
  Others may have the same problem.
- **The grader is not an OS sandbox.** Testbenches are screened after macro expansion for file access, `include`,
  system calls and reads inside the circuit, and see neutral file names. Run hostile code in a container.
- **Public answers.** The reference checkers and generators are in this repository, so future models may have seen
  them. Give a solver only `spec.md`.

## Related work

- [RTLReviewBench](https://arxiv.org/abs/2611.21678): models review RTL without simulating it, and rarely miss bugs but
  often reject correct code. Our December runs point the same way for written testbenches. The 18 newer ones do not.
- [DVBench](https://arxiv.org/abs/2611.25066): complete UVM verification tasks for agents.
- [CVDP](https://arxiv.org/abs/2506.14074): a broad set of RTL design and verification tasks.
- [PerfReasoning](https://arxiv.org/abs/2609.04476): reasoning about hardware performance and writing performance models.
- [RTL-OPT](https://arxiv.org/abs/2601.01765): RTL code optimization.

A search in December 2026 found no benchmark that grades testbenches on functionally correct but slow RTL.
That is the result of a search, not a claim to be first.

## Who did what

The maintainer, a chip design verification engineer, set the goal, approved the plan, asked for harder problems
and for a comparison across models, and decides what is published. Claude, an AI model by Anthropic, surveyed
earlier work and wrote the specifications, circuits, reference checkers, grader and this text. Claude models were
also among the models tested. History and recovered files: [PROVENANCE.md](PROVENANCE.md).

## License

[MIT](LICENSE)
