# Provenance

- **3 to 8 December 2026:** the maintainer and Claude built the problems, the grader and the first runs on a private computer.
- **26 December 2026:** the working folder was not at hand. The source was rebuilt by replaying the recorded file writes and
  edits from the session logs, then checked. All 20 problems passed the original self-tests.

| Part | State |
|---|---|
| Specs, circuit generators, reference checkers for p01 to p20 | recovered. Where the logs also show the file being read later, the text matches |
| Core circuits (163) | recovered, same number per problem as in the recorded scores |
| p05 long-stall circuits | recovered, then rewritten with a shared helper. Same defect, same 40-cycle trigger |
| Stall pairs in p02, p03, p04, p10, p11 and the short twins in p05 | new |
| Reference checkers of those six problems | long stalls added; p05 also gained a short write stall |
| p01 spec | translated from Korean |
| p07 spec | one sentence added (see RESULTS.md) |
| Grader | recovered, then extended: screening, neutral file names, output limit, stall pairs scored apart |
| Model runner and report | rewritten. The part that calls models has not been run in this version; the 18 new replies were collected outside it and graded with it |
| Recorded scores | copied from printed output |
| Saved model replies from December | **not recovered** |
| 18 replies on the stall pairs, 26 December 2026 | new, kept as written in `results/stall_replies_2026-12-26` |
