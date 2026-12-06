"""Download current OSM2CAI records for the IDs in the saved catalogue."""

import json
import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def fetch_trail(trail_id):
    url = f"https://osm2cai.cai.it/api/v2/hiking-route-osm/{trail_id}"
    for attempt in range(1, 4):
        try:
            with urlopen(url, timeout=60) as response:
                trail = json.load(response)
            break
        except (TimeoutError, URLError) as error:
            permanent_http_error = isinstance(error, HTTPError) and error.code not in (
                502, 503, 504
            )
            if permanent_http_error or attempt == 3:
                raise
            print(f"Attempt {attempt} failed: {error}", flush=True)
            time.sleep(5 * attempt)

    if not isinstance(trail, dict) or trail.get("type") != "Feature":
        raise ValueError(f"Unexpected response for trail {trail_id}")
    return trail


def main():
    project_root = Path(__file__).resolve().parents[1]
    index_path = project_root / "data" / "raw" / "trails_ids.json"
    output_folder = project_root / "data" / "downloads" / "osm2cai"

    with index_path.open(encoding="utf-8-sig") as file:
        trail_index = json.load(file)
    if not isinstance(trail_index, dict) or any(
        not trail_id.isascii() or not trail_id.isdecimal() for trail_id in trail_index
    ):
        raise ValueError("Expected an index keyed by numeric trail IDs")

    if output_folder.resolve() != output_folder:
        raise ValueError(f"Download folder must not be redirected: {output_folder}")
    output_folder.mkdir(parents=True, exist_ok=True)

    for trail_id in trail_index:
        destination = output_folder / f"{trail_id}.json"
        if destination.exists():
            print(f"Skipping trail {trail_id}: already downloaded")
            continue

        print(f"Downloading trail {trail_id}...", flush=True)
        trail = fetch_trail(trail_id)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=output_folder, delete=False
        ) as file:
            temporary_path = Path(file.name)
            try:
                json.dump(trail, file, ensure_ascii=False, indent=2)
                file.close()
                temporary_path.replace(destination)
            finally:
                temporary_path.unlink(missing_ok=True)
        print(f"Saved trail {trail_id}")
        time.sleep(1)

    print(f"Finished! Files are in: {output_folder}")


if __name__ == "__main__":
    main()
