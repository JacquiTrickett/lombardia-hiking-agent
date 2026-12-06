# Session 3 guided run · Whole-hike calculation check

Source: `data/raw/downloaded_trails/`. Script: `src/03_verify_whole_hike.py`.
Calculation: `src/whole_hike.py`. Expected results come from the hand-worked examples in `results/session_3/guided/02_input_check.md` and the approved total limits.

The example limits are 8 km and 400 m of whole-hike ascent. This step checks those two limits only.

| Trail file ID | Scenario | Distance (km) | Ascent (m) | Result |
| --- | --- | ---: | ---: | --- |
| `11092843` | mapped loop | 3.7 | 337 | Within both limits |
| `15084123` | same-trail out-and-back | 10 | 784 | Over limit |
| `10047631` | mapped loop (if confirmed) | 2.9 | 47 | Unconfirmed, secondary only |
| `10047631` | same-trail out-and-back (if confirmed) | 5.8 | 282 | Unconfirmed, secondary only |

Verified examples: 3. Within both limits: 1. Over limit: 1. Secondary trails: 1.
The secondary trail contributes zero to the within-limits count. This example count does not establish eligibility for the Bergamo shortlist.
