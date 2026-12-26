# Results

Two kinds of evidence, kept apart on purpose.

## 1. Rerun now (26 December 2026, no model calls)

Linux, Icarus Verilog 12.0. Reproduce with `python check.py` and `python experiments/random_backpressure.py`.

| Check | Result |
|---|---|
| Reference checker on all 177 circuits | 177 right |
| Always-PASS and always-FAIL checkers | solve 0 of 20 problems |
| Reference with its corner traffic switched off (17 problems) | solves 0 of 17 |
| Reference with only the long stalls removed (6 problems) | misses 7 of 7 `bad_long_*`, catches 7 of 7 `bad_short_*`, right on all core circuits |
| VALID and payload stability (18 problems) | no violation |

## 2. Recorded earlier (6 to 8 December 2026, not rerun)

These numbers were copied from the output printed at the time. The replies themselves are not in this repository,
so nobody can check them from here. **One run per model and problem.** The runs used the model names `haiku`,
`sonnet` and `opus` in the Claude command line tool; exact model versions were not recorded.

"claude" is one reply with no tools. "agent" may also simulate its own circuits, up to 20 times.

**Problems fully solved, p01 to p13**

| Model | One reply | With a simulator |
|---|---|---|
| haiku | 7 of 13 | 9 of 13 |
| sonnet | 6 of 13 | 8 of 13 |
| opus | 9 of 13 | 8 of 13 |

With one run each, differences of one or two problems mean nothing. Full table, including p14 to p20:
[results/recorded_2026-12-07.csv](results/recorded_2026-12-07.csv).

**What went wrong, all graded problems**

| Run | Slow circuits missed | Correct circuits rejected | No verdict (did not compile, or timed out) |
|---|---|---|---|
| claude/haiku | 1 of 58 | 10 of 56 | 11 of 114 |
| claude/sonnet | 0 of 58 | 9 of 56 | 16 of 114 |
| claude/opus | 1 of 58 | 1 of 56 | 20 of 114 |
| agent/haiku | 2 of 82 | 4 of 74 | 0 of 156 |
| agent/sonnet | 3 of 86 | 9 of 77 | 5 of 163 |
| agent/opus | 0 of 66 | 7 of 62 | 4 of 128 |
| Total | **7 of 408** | **40 of 381** | 56 of 789 |

"AI cannot catch slow hardware" is **not** what this shows. Slow circuits were rarely missed. Correct ones were
rejected more often, and 19 of those 40 rejections came from p07, whose wording was unclear.

**The long-stall hint (p05 only)**

Two circuits that slow down only after 40 stalled cycles were added to p05 and the six saved replies were graded again.

| Circuit | Missed by |
|---|---|
| slow after a long write-data stall | 5 of 6 |
| slow after a long write-response stall | 1 of 6 |

Treat this as a hypothesis. It is one problem, and the circuits were designed **after** the replies had been seen.
There was no short-stall twin then, so stall length was not shown to be the cause.

## Known problems with the recorded runs

- **p07** did not say that a burst may leave before its request is accepted. Of two rejections that were traced, one
  came from assuming the opposite. The wording is fixed, so old p07 scores are not comparable.
- **p01** was sent in Korean. The requirement is the same in the English version here.
- **p05** scores use the 9 core circuits, as now. The stall circuits are counted separately.
- **Feedback leak:** the `simulate` tool compiles only text that the model sends and returns only that run's output. It
  returned no score and no hidden circuit. The file-access filter of the time did not expand macros, so a deliberate
  bypass was possible. The replies would have to be read to rule it out. The filter now expands macros first.
- Free models from other vendors were also tried. Most calls failed or were rate-limited, so those scores are left out.

## Next run

Six problems with stall pairs, 3 models, 3 fresh replies each: 54 calls. The rule is fixed before any reply is seen:

- Compare `bad_short_*` and `bad_long_*` **within the same reply**.
- Count only replies that compile and accept at least one correct circuit.
- Say that models miss long-stall bugs only if the long twin is missed while the short one is caught in at least 30% of
  the usable pairs, in at least 4 of the 6 problems.
- Otherwise publish that the hint did not hold.
