# Session 3 guided run · Bergamo trail filters

Source: `data/raw/downloaded_trails/`. Script: `src/04_filter_guided_bergamo.py`.
Request: `results/session_3/guided/request.md`.

Bergamo railway station is fixed at 45.691017° N, 9.675230° E. [Visit Bergamo station map](https://www.visitbergamo.net/en/oggetto/bathroom-train-station/)
The snapshot supplies starting-place names and mapped coordinates. This run uses the first mapped coordinate where a starting place is named and the segment endpoints match exactly in stored order. Proximity represents straight-line distance to that mapped start. The calculation uses unrounded values, with trail file ID as the tie-break.

## Filter counts

| Filter | Records remaining | Records removed at this step | Reason |
| --- | ---: | ---: | --- |
| Original trail records | 1,436 | — | Full snapshot |
| Establish mapped start | 359 | 1,077 | Start is unconfirmed under the named-start and ordered-geometry rule |
| Start within 25 km of station | 22 | 337 | Outside the radius |
| CAI grade T or E | 17 | 5 | Recorded grade outside the allowed set |
| Whole hike within 8 km and 400 m | **0** | 17 | 5 over a whole-hike limit and 12 unconfirmed |
| Display limit | 0 | 0 | Eligible trails beyond the display limit |

## Confirmed matches shown

No confirmed matches.

## Secondary options

12 trails have at least one conditional scenario with a known distance and no known whole-hike limit violation. They contribute zero to the eligible count.

| Trail file ID | Trail | Mapped start (lat, lon) | From station | CAI grade | Scenario | Whole-hike length | Whole-hike ascent | Saved passability |
| --- | --- | --- | ---: | --- | --- | ---: | ---: | --- |
| `12211277` | Olera (Alzano Lombardo) → Canto Basso | Olera (Alzano Lombardo) (45.763923, 9.686775) | 8.16 km | E | If confirmed as mapped loop | 1.2 km | 10 m | sconosciuto |
| `12211277` | Olera (Alzano Lombardo) → Canto Basso | Olera (Alzano Lombardo) (45.763923, 9.686775) | 8.16 km | E | If confirmed as same-trail out-and-back | 2.4 km | 347 m | sconosciuto |
| `12246163` | Cornale (Pradalunga) → Roccolo delle Pozzette (incrocio 539A) | Cornale (Pradalunga) (45.736079, 9.780737) | 9.60 km | E | If confirmed as mapped loop | 1.8 km | 278 m | sconosciuto |
| `12246163` | Cornale (Pradalunga) → Roccolo delle Pozzette (incrocio 539A) | Cornale (Pradalunga) (45.736079, 9.780737) | 9.60 km | E | If confirmed as same-trail out-and-back | 3.6 km | 305 m | sconosciuto |
| `12484082` | Incrocio 537 → Monte Cornagera (incrocio 521) | Incrocio 537 (45.792521, 9.774224) | 13.65 km | E | If confirmed as mapped loop | 0.6 km | 120 m | sconosciuto |
| `12484082` | Incrocio 537 → Monte Cornagera (incrocio 521) | Incrocio 537 (45.792521, 9.774224) | 13.65 km | E | If confirmed as same-trail out-and-back | 1.2 km | 120 m | sconosciuto |

Passability labels come from the saved trail records. Weather and current conditions are pending further evidence.
