# Session 3 guided run · Route type cross-check

Source: `data/raw/downloaded_trails/`. Script: `src/02b_check_route_types.py`.

The geometry check joins mapped segments at exact longitude and latitude positions. A closed circuit is a single connected graph where every point joins two edges. An open path has two endpoints and no branches. Disconnected paths, branches, and repeated edges are marked ambiguous. Small coordinate gaps can make otherwise valid routes ambiguous.

| Primary route flag | Closed circuit | Open path | Ambiguous | Secondary yes | Secondary no | Secondary absent |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| yes | 21 | 15 | 33 | 2 | 1 | 66 |
| no | 0 | 370 | 14 | 0 | 21 | 363 |
| unknown | 0 | 904 | 79 | 4 | 30 | 949 |

The secondary flag matched the primary flag in 23 of 24 records where both were present. The primary flag is a catalogue reference. The secondary flag and shape may draw on the same mapping data.

Among 983 unknown primary flags, **30 have agreement between a clear mapped shape and the secondary flag**. These comprise 0 mapped loops and 30 mapped open routes.
The remaining 953 are unresolved under this check, including 4 with a direct conflict between a clear shape and the secondary flag.

## Corroborated mapped route types

Geometry lengths sum the stored segments using horizontal great-circle distances. The comparison checks the length of the mapped line. It does not measure access walks, a separate return, or actual field conditions.

| Trail file ID | Mapped route type | Recorded distance (km) | Measured geometry (km) | Absolute difference (km) |
| --- | --- | ---: | ---: | ---: |
| `14325616` | Open route | 45.7 | 45.86 | 0.16 |
| `14598358` | Open route | 2.4 | 2.41 | 0.01 |
| `14598519` | Open route | 1.6 | 1.62 | 0.02 |
| `14634424` | Open route | 1.2 | 2.76 | 1.56 |
| `18670560` | Open route | 0.7 | 0.66 | 0.04 |
| `19667668` | Open route | 1.1 | 1.06 | 0.04 |
| `19792366` | Open route | 20.7 | 20.59 | 0.11 |
| `19919614` | Open route | 1.4 | 1.35 | 0.05 |
| `19920553` | Open route | 19 | 19.02 | 0.02 |
| `19921245` | Open route | 3.6 | 3.62 | 0.02 |
| `19921956` | Open route | 2 | 1.96 | 0.04 |
| `19922017` | Open route | 3.7 | 5.19 | 1.49 |
| `19923789` | Open route | 2.9 | 2.90 | 0.00 |
| `19925211` | Open route | 2.9 | 2.78 | 0.12 |
| `19925269` | Open route | 2.4 | 2.35 | 0.05 |
| `19926326` | Open route | 3.3 | 1.77 | 1.53 |
| `19926388` | Open route | 1.6 | 1.57 | 0.03 |
| `19927310` | Open route | 0.2 | 5.31 | 5.11 |
| `19930911` | Open route | 1.2 | 3.12 | 1.92 |
| `19930923` | Open route | 3.5 | 1.19 | 2.31 |
| `19935780` | Open route | 1.4 | 1.37 | 0.03 |
| `19938496` | Open route | 3.6 | 4.08 | 0.48 |
| `19997028` | Open route | 4.2 | 4.27 | 0.07 |
| `20012037` | Open route | 4.7 | 4.65 | 0.05 |
| `20247929` | Open route | 9 | 8.97 | 0.03 |
| `20250951` | Open route | 5.3 | 5.32 | 0.02 |
| `21745343` | Open route | 1.8 | 0.76 | 1.04 |
| `7657416` | Open route | 2.5 | 2.09 | 0.41 |
| `9548168` | Open route | 4.8 | 12.76 | 7.96 |
| `9962368` | Open route | 9.5 | 9.46 | 0.04 |

17 of 30 comparable distances are within 0.1 km before rounding. This is a descriptive comparison, not a rule for accepting a hiking distance.

This check uses the saved files only. No public trail page or field evidence was used to verify a route independently. An open route still needs an explicit return plan before its whole-hike totals can be evaluated.
