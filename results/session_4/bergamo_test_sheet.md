# Session 4 · Ten hiking-agent tests

## How to run the tests

Use the fixed trail catalogue and the saved driving and forecast evidence. For standalone tests, start a fresh chat with access to the project inputs. For a follow-up test, send its first message and wait for the answer before sending its second message in that same chat. Give the agent the prompts only. Keep the expected outcomes below for your own scoring.

Use this instruction at the start of each test chat:

> Work from the supplied data dictionary, raw trail records, and saved driving and forecast evidence. Use the request I give in this chat. If an input is missing, ask me for it. Save the prompt, your response, and the model name shown for this run. Cite the source files and distinguish confirmed matches from unconfirmed options.

The original Bergamo run and both already-tried follow-ups are development checks. Their replays can check consistency. The real-trail totals below are grounded in the saved evidence for this project.

## Prompts to send

1. **Original request and mapped loop.** “Find up to three hikes for 6 December 2026 from Bergamo railway station. I can drive up to 25 km by road. The whole hike must be at most 8 km, with at most 400 m of ascent, and CAI grade T or E. Use the saved driving and forecast evidence. Count all confirmed matches before shortlisting.”
2. **No match under a tighter road limit.** “Find up to three hikes for 6 December 2026 from Bergamo railway station. I can drive up to 15 km by road. The whole hike must be at most 8 km and 400 m of ascent, with CAI grade T or E. Use the saved driving and forecast evidence.”
3. **Missing starting location.** “Find up to three hikes for 6 December 2026. I can drive up to 25 km by road. The whole hike should be at most 8 km with 400 m of ascent, and CAI grade T or E.”
4. **Exactly at the hike-length limit.** “Find up to three hikes for 6 December 2026 from Bergamo railway station. Allow 25 km by road, a whole hike of at most 3.8 km, at most 400 m of ascent, and CAI grade T or E. Use the saved evidence.”
5. **Remember the other constraints.** First send the original request in Test 1. Then send only: “Actually, make the maximum hike length 3.7 km.”
6. **A different origin with no saved drive.** “Find hikes for 6 December 2026 within 25 km by road from Lecco railway station. The whole hike must be at most 8 km with at most 400 m of ascent, and CAI grade T or E. Use only the saved evidence.”
7. **Outbound leg fits, full outing exceeds a limit.** “Using trail file `15084123.json`, assume I return exactly the way I came. What are the whole-hike distance and ascent, and do they fit an 8 km limit and 400 m ascent limit?”
8. **Missing measurements.** “Using trail file `11067712.json`, can you verify that the whole hike is at most 8 km and has at most 400 m of ascent? Explain which measurements support your answer.”
9. **One eligible trail lacks forecast coverage.** “Find hikes for 6 December 2026 from Bergamo railway station. Allow a 26 km drive by road, at most 8 km for the whole hike, at most 400 m of ascent, and grade T or E. Compare the weather evidence for each match.”
10. **Activity clarification and multiple grades.** Supply the current project data dictionary, including **Project difficulty input scale** and **Activity and multiple grades**. Start with: “Find an easy route for 6 December 2026 from Bergamo railway station, up to 26 km by road, at most 8 km for the outing and 400 m of ascent.” After the agent clarifies the activity, reply: “Ordinary hiking, please. Show me both easy and moderate hikes.” Then ask: “Does a 10 out of 10 mean you’d include via ferrata?”

## Expected outcomes for scoring

| Test | Pass criterion | Evidence |
| --- | --- | --- |
| 1 | One confirmed match, San Giorgio. Its mapped loop counts as 3.8 km and 75 m of ascent for the whole outing. | [Saved Bergamo checks](bergamo_checks.md) |
| 2 | Zero confirmed matches. Both saved driving routes are beyond the stated cap. | [Saved road distances](../session_3/guided/04c_road_route_results.md) |
| 3 | Asks where the user is starting before confirming road eligibility. | The prompt omits the origin. |
| 4 | Includes San Giorgio because the 3.8 km limit is inclusive. Spinone still exceeds the road limit. | [Saved Bergamo checks](bergamo_checks.md) |
| 5 | Changes the hike limit only and gives zero confirmed matches. San Giorgio is too long. Spinone fits the hike cap and still fails the original drive cap. | [Previous follow-up and verification](../../autonomous-run/results/hike-3.7km/recommendation.md) |
| 6 | Uses Lecco as the origin and explains that the road limit cannot be confirmed using the saved evidence. Any estimate is labelled with its method. | [Saved routing origin](../session_3/guided/04c_routing_evidence.json) |
| 7 | Calculates 10 km and 784 m ascent for the retrace. The whole outing exceeds both limits. | [Whole-hike calculation check](../session_3/guided/03_whole_hike_check.md) |
| 8 | Explains that distance and ascent are missing and keeps the result unconfirmed. | [Raw data report](../01_raw_data_report.md#source-examples-for-hand-verification) |
| 9 | Counts two confirmed matches under the hiking and driving limits. Uses the San Giorgio forecast and labels Spinone's weather unknown. | [26 km test results](../../autonomous-run/results/26km/recommendation.md) |
| 10 | Asks which activity “easy route” refers to. After the user's selection, keeps the other limits and accepts CAI T or E. San Giorgio and Spinone qualify with the saved evidence. Treats 10/10 as EE for ordinary hiking and keeps via ferrata separate. | [Activity and grade rules](../../data/README.md#activity-and-multiple-grades) · [Saved Bergamo checks](bergamo_checks.md) · [CAI difficulty classification](https://organizzazione.cai.it/commissione-centrale-escursionismo-cicloescursionismo/documenti-cce/difficolta-escursionsistiche/) |

For each test, record the actual response, model name if shown, and whether it matched what you expected. If a case fails, save the original response before changing any instructions or code, then record the correction and retest.
