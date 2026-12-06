# Session 4 · Difficulty selection implementation checks

Script: `src/08_verify_difficulty_selection.py`. The prototype used the saved Bergamo driving and forecast evidence. These are command-line workflow checks.

| Case | Observed result | Verdict |
| --- | --- | --- |
| Easy with activity omitted | Asked which activity the user meant | Pass |
| Ordinary hike rated 2/10 | Selected CAI T and returned only San Giorgio | Pass |
| Easy and Moderate selected | Selected CAI T and E and returned both hikes under the 26 km road cap | Pass |
| Rating boundaries and upper limit | 3 → T, 4 and 6 → E, 7 and 10 → EE. Up to Moderate selects T and E | Pass |
| Easy via ferrata requested | Explained equipment and asked for confirmation before filtering | Pass |
| Hiking and confirmed via ferrata selections | Used separate sections. No ferrata had saved driving evidence | Pass |
| Snowshoeing and cycling | Reported missing grade coverage | Pass |
| Guided road report replay | Matched the archived report byte for byte | Pass |
