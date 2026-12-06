# Session 3 guided run · Whole-hike input check

Source: `data/raw/downloaded_trails/`. Script: `src/02_inspect_whole_hike_inputs.py`.

This inventory covers the whole catalogue. A usable measurement is a finite, non-negative JSON number. Null, absent, or text values do not count as usable.

| Recorded `roundtrip` | Records | Usable distance | Usable ascent | Usable descent | Usable distance and ascent | All three usable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `"no"` | 384 | 384 | 383 | 384 | 383 | 383 |
| `"yes"` | 69 | 58 | 58 | 58 | 57 | 57 |
| `absent` | 1 | 1 | 1 | 1 | 1 | 1 |
| `null` | 982 | 956 | 954 | 947 | 954 | 947 |

The route flag says whether a mapped route is circular. A `no` flag supports considering a same-trail return as an itinerary choice. It does not confirm current access or establish a different return route.

## Examples from the original records

- **Mapped loop, `11092843.json`.** The circular flag is `yes`. The stored first and last positions match. Use the mapped values once, giving **3.7 km** and **337 m** of ascent.
- **Same-trail out-and-back calculation, `15084123.json`.** The circular flag is `no`. Retracing the route gives 5 × 2 = **10 km** and 327 + 457 = **784 m** of ascent.
- **Unknown route type, `10047631.json`.** The circular flag is `null`. The record gives 2.9 km, 47 m of ascent, and 235 m of descent. The route type must be established before choosing a whole-hike calculation.

These examples illustrate the distance and ascent calculations. Proximity to Bergamo, weather, and shortlist eligibility are evaluated in later steps.
