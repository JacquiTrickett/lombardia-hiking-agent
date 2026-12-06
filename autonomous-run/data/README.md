# Lombardia trail data dictionary

## Source and structure

The raw files are a saved snapshot of trail records from OSM2CAI, the Club Alpino Italiano (CAI) trail catalogue platform. Keep the original JSON files in `raw/` and write processed data to `derived/`. Source attribution is Club Alpino Italiano and © OpenStreetMap contributors. CAI publishes INFOMONT under the Open Database License (ODbL). [OSM2CAI documentation](https://catastorei.gitbook.io/documentazione-osm2cai) · [CAI source and licensing](https://www.cai.it/sentieri-e-rifugi/infomont/) · [OpenStreetMap attribution](https://www.openstreetmap.org/copyright)

| File or field | Raw type | Meaning and units |
| --- | --- | --- |
| `raw/trails_ids.json` | Object | Index keyed by the trail file ID. Values are date-and-time strings. The timestamp’s exact event and timezone are unverified. |
| `raw/downloaded_trails/<id>.json` | Object | One GeoJSON trail feature per file. Use the filename ID to trace results to the raw record. |
| `type` | Text | GeoJSON object type, observed as `Feature`. |
| `properties` | Object | The trail attributes listed below. |
| `geometry` | Object | The mapped trail geometry. |
| `geometry.type` | Text | Geometry type, observed as `MultiLineString`. |
| `geometry.coordinates` | Nested arrays | Line segments made up of positions in longitude, latitude order. Horizontal coordinates are in decimal degrees. GeoJSON defines an optional third ordinate in metres. [GeoJSON standard](https://www.rfc-editor.org/rfc/rfc7946#section-3.1.1) |

## Route attributes under `properties`

| Field | Raw type when populated | Meaning and units |
| --- | --- | --- |
| `distance` | Number | Length of the mapped route in kilometres. Use it for the route as mapped. A separate return leg requires separate evidence. |
| `ascent` | Number or text | Total elevation gain along the recorded route, in metres. Text requires validation before numeric use. |
| `descent` | Number or text | Total elevation loss along the recorded route, in metres. Text requires validation before numeric use. |
| `cai_scale` | Text | CAI difficulty code. See the key below. |
| `duration_forward` | Number or text | Estimated time from `from` to `to`. Minutes are the working interpretation of numeric values. |
| `duration_backward` | Number | Estimated time from `to` to `from`. Minutes are the working interpretation of numeric values. |
| `ele_from` | Integer | Elevation at the start. Metres are the working interpretation. |
| `ele_to` | Integer | Elevation at the end. Metres are the working interpretation. |
| `ele_min` | Integer | Lowest recorded elevation. Metres are the working interpretation. |
| `ele_max` | Integer | Highest recorded elevation. Metres are the working interpretation. |
| `roundtrip` | Text | Source flag for a circular route, recorded as `yes` or `no` when known. |
| `from` | Text | Recorded starting place. |
| `to` | Text | Recorded ending place. |
| `name` | Text, object, or array | Route name, sometimes localized or structured. Preserve its original form in the raw files. |
| `ref` | Text | Trail reference or signposted route code. |
| `id` | Integer | Internal OSM2CAI record ID. |
| `relation_id` | Integer | OpenStreetMap route relation ID. |
| `osm_id` | Integer | OpenStreetMap ID when supplied. |
| `network` | Text | OSM walking-network code. Preserve the source spelling. |
| `taxonomy_where` | Object | Geographic classification keyed by location identifiers. Values are source metadata. Use the geometry for proximity. |
| `public_page` | Text | URL of the OSM2CAI trail page. |
| `source` | Text | Source or survey attribution. |
| `sda` | Integer | OSM2CAI catalogue or validation stage code. |
| `issues_status` | Text | Recorded passability status. It describes the saved record. |
| `issues_description` | Text | Notes associated with the issue or passability report. |
| `issues_last_update` | Text | Source date or timestamp for the issue update. |
| `updated_at` | Text | Source last-update timestamp for the record. |
| `validation_date` | Text | Source date associated with record validation. |
| `description` | Text | Free-text route description. |
| `excerpt` | Text | Short descriptive excerpt. |
| `itinerary` | Array | Linked itinerary entries. Some arrays are empty. |
| `layers` | Array of integers | Map or publication layer identifiers. |

The CAI mapping conventions specify kilometres for distance, metres for ascent and descent, and the two directions of travel for durations. They show time in hours and minutes in the OSM tags. The raw export stores many durations as numbers without unit labels, so the minute interpretation of those values remains provisional. The elevation fields follow the metre convention as a working assumption. [CAI mapping conventions](https://wiki.openstreetmap.org/wiki/IT:CAI) · [CAI technical data model](https://www.cai.it/wp-content/uploads/2025/07/3-catasto-digitale-rei.pdf#page=8)

### CAI difficulty key

| Raw code | Meaning |
| --- | --- |
| `T` | *Turistico*. |
| `E` | *Escursionistico*. |
| `EE` | *Escursionisti esperti*. |
| `EEA` | *Escursionisti esperti con attrezzatura*. |
| `EEA:F` | Raw spelling consistent with CAI’s `EEA-F` easy via ferrata subgrade. Preserve the colon in raw data. |

[Official CAI difficulty classification](https://organizzazione.cai.it/commissione-centrale-escursionismo-cicloescursionismo/documenti-cce/difficolta-escursionsistiche/)

## Additional export properties

These are platform or supporting metadata. Each field is listed for traceability. Treat an unverified definition or unit as unknown when interpreting the raw data.

| Field | Raw type when populated | Meaning and units |
| --- | --- | --- |
| `activities` | Text | Activity metadata. Allowed values are unverified. |
| `allow_print_pdf` | Boolean | PDF printing setting. |
| `audio` | Null observed | Audio metadata placeholder. |
| `color` | Null observed | Display colour placeholder. |
| `dem` | Object | Terrain elevation model metadata. Contains `points_order`, whose convention is unverified. |
| `dem_data` | Object | Terrain model calculations, including distance, ascent, descent, directional durations, elevation, and a loop flag. See below. |
| `difficulty` | Array | Additional difficulty metadata. Use `cai_scale` for the CAI grade. |
| `difficulty_i18n` | Null observed | Localized difficulty metadata placeholder. |
| `distance_comp` | Number | Computed route length in kilometres in the published OSM2CAI model. [Calculation in source code](https://github.com/webmappsrl/osm2cai2/blob/main/app/Models/HikingRoute.php#L183-L198) |
| `elevation_chart_image` | Text | Elevation chart image reference. |
| `geohub_id` | Integer | GeoHub record identifier. |
| `geohub_synced_at` | Text | GeoHub synchronization timestamp. |
| `import_method` | Null observed | Import method metadata placeholder. |
| `manual_data` | Object | Alternate measurement values from the source’s manual data section. See below. |
| `mbtiles` | Text | Map tile data reference. |
| `not_accessible` | Boolean | Source accessibility flag. Its scope is unverified. |
| `not_accessible_message` | Null observed | Message associated with the accessibility flag. |
| `osm_data` | Object | Nested source OpenStreetMap tags. See below. |
| `osmid` | Text | Alternate OpenStreetMap identifier field. |
| `out_source_feature_id` | Integer | Feature identifier in an external source. Exact source is unverified. |
| `related_url` | Null observed | Related web link placeholder. |
| `searchable` | Text | Source search or indexing metadata. Exact semantics are unverified. |
| `sicai` | Object | Supporting trail metadata in the source’s SICAI section. See below. |
| `signage` | Object | Signage metadata with `checkpoint`, `checkpoint_order`, and `export_ignore`. Their source-specific formats are unverified. |
| `skip_geomixer_tech` | Boolean | Platform export flag. Exact effect is unverified. |
| `slope` | Text | Slope metadata. Its calculation and units are unverified. |
| `source_id` | Null observed | Source identifier placeholder. |
| `taxonomy_wheres_show_first` | Null observed | Geographic display-order metadata placeholder. |

- `manual_data` contains `ascent`, `descent`, `distance`, `duration_forward`, `duration_backward`, `ele_from`, `ele_to`, `ele_min`, and `ele_max`. These are alternate values for the same concepts. Their nested units are unverified.
- `dem_data` contains the same named measurements plus `duration_forward_hiking`, `duration_backward_hiking`, `duration_forward_bike`, `duration_backward_bike`, and `round_trip`. The duration suffix identifies the activity. The nested units and the flag’s encoding are unverified.
- `osm_data` carries raw tags for route type, network, identifiers, names and endpoints, difficulty, source and status metadata, notes, descriptions, stages, and signage symbols. Treat it as source metadata.
- `sicai` contains source fields for dates, description, notes, parking, passability, accommodation points, reports, signage, sections, stations, stages, and verification. Their formats are unverified.

## How to read the data in this project

- An omitted key, JSON `null`, an empty value, an unexpected type, and a numeric zero are distinct. A trail with a missing or unusable measurement cannot be confirmed against a hard limit on that measurement.
- Route length follows the mapped trail. For the Bergamo driving request, compare the road distance from the station to the documented trailhead against the road limit. Show estimated driving time separately from the whole-hike figures. A straight-line estimate can screen routes or describe an unconfirmed option when a driving route is unavailable.
- Use separate dated, location-specific evidence for forecasts. If that evidence is unavailable, report weather as unknown.
- Use the structured source fields for the initial filters. Retain the original record identifier so each claim can be checked against its source.
