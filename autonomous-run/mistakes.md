# Agent mistakes and verification evidence

## 4 December 2026 · Session 3 autonomous Bergamo run

**Prompt.** “Read `run_prompt.md` and complete the autonomous Bergamo analysis in this folder. Use the saved routing and forecast evidence. Choose and verify your own method, then save the recommendation, filter counts, and decisions in `results/`.”

**Model.** Codex, based on GPT-6. The exact serving model ID and version were unavailable. [Run evidence](results/run_evidence.md)

### A complete mapped outing failed the loop check

The autonomous filter required every segment endpoint in a loop to have degree two, meaning exactly two incident segment ends. It therefore excluded Monte Magno (CAI 506, trail file `4558985`) as a mismatch between the circular flag and the trace. That rule was too strict for an outing with a shared approach.

The retest examined every consecutive pair of saved vertices and kept the number of times each edge appeared. The trace contains a ring and a roughly 615 m approach recorded twice, which together form a complete closed outing. The saved CAI E route is 6.8 km with 357 m of ascent and passes the hiking limits. The corrected rerun accepted it and raised the autonomous hiking-stage tally from 118 to 119. Monte Magno fails the guided geographic proximity screen and has no saved car route. San Giorgio remains the sole confirmed eligible hike. [Original filter counts](results/bergamo_before_geometry_fix.json) · [Retest findings](results/comparison.md#review-of-the-16-geometry-exclusions) · [Retest audit](results/geometry_review_audit.json)

### Two connected traces were labelled disconnected

The autonomous filter joined lines only at stored segment endpoints. It labelled Voltino–Monte Bestone (CAI 161, `4225834`) and Pieve–Pregasio (CAI 142, `8042203`) disconnected. The retest found that each trace connects at a saved interior vertex. The original filter reported a limitation of its graph as a property of the trail.

Both traces are branched. The saved evidence leaves the intended outbound path and applicable out-and-back totals unconfirmed. Pieve–Pregasio’s third arm is a single 1.12 m edge and could be a digitizing artifact, but removing it would require an assumption. The review corrected the exclusion reasons and retained both trails as unconfirmed. [Original exclusion reasons](results/comparison_before_geometry_fix.json) · [Retest findings](results/comparison.md#review-of-the-16-geometry-exclusions) · [Retest audit](results/geometry_review_audit.json)

### Retest implications

`src/review_bergamo_geometry.py` reproduced the findings across all 16 disputed records. It also found saved connector traces for two apparent loop gaps. The connectors clarify how the routes could close, but their contribution to whole-hike ascent remains unconfirmed. The original counts and per-trail comparison preserve the decisions that the review checked. [Reproducible review](src/review_bergamo_geometry.py) · [Retest audit](results/geometry_review_audit.json)

### Fix and rerun

**Prompt.** “Please fix the geometry check, rerun the autonomous analysis on the saved evidence, and update the results and mistakes.md with what changed.”

The filter now joins consecutive saved vertices wherever they coincide and keeps the number of recorded traversals on each edge. It confirms a loop when the complete trace can be walked as a closed circuit and confirms an out-and-back when it can be walked from one terminal point to another, then retraced. The branches on Voltino–Monte Bestone and Pieve–Pregasio still leave the outbound paths unconfirmed. Their ledger entries now give that reason.

The rerun raised confirmed route types from 301 to 309. Seven of the eight additional traces still fail a hike measurement check. Monte Magno reaches the trailhead stage, where the saved evidence does not corroborate its start or supply car routing. The eligible count is one and the San Giorgio recommendation stands. Regression checks passed on the saved traces, the evidence-first verification reproduced the eligible count, and the input fingerprint and replayed outputs matched. [Corrected filter counts](results/recommendation.md#filter-counts) · [Updated ledger](results/filter_ledger.csv) · [Verification](results/verification.txt)

## 4 December 2026 · Bergamo driving-limit follow-up

With two eligible trails, the verifier exposed an ordering assumption. The row ledger is ordered by file ID and the shortlist is ranked by road distance. Comparing the lists in order raised a false failure, which the single eligible trail in the original run had masked. The verifier now checks ledger membership by ID and verifies shortlist order separately against the saved road results. Both the original and revised limits passed the retest. [Follow-up verification](results/26km/verification.txt)
