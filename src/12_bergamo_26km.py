"""Reproduce the named handoff with only its road cap changed."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/session_4/bergamo-26km'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, 'src/07_hiking_agent.py', '--activity', 'hiking',
               '--difficulty', 'T', '--difficulty', 'E', '--origin',
               'Bergamo railway station', '--date', '2026-12-06',
               '--road-km', '26', '--hike-km', '8', '--ascent-m', '400']
    run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
    (OUT / 'search.txt').write_text(run.stdout)
    print(run.stdout)
    spec = importlib.util.spec_from_file_location('comparison', ROOT / 'src/11_compare_saved_bergamo.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    routing = json.loads((ROOT / 'results/session_3/guided/04c_routing_evidence.json').read_text())
    rows = []
    for dest, metres, seconds in zip(routing['destinations'], routing['matrix']['response']['distances'][0],
                                    routing['matrix']['response']['durations'][0], strict=True):
        record = json.loads((ROOT / f"data/raw/downloaded_trails/{dest['trail_id']}.json").read_text())
        p = record['properties']
        rows.append(dict(id=dest['trail_id'], name=dest['name'], road_km=metres / 1000,
                         drive_minutes=round(seconds / 60), hike_km=p['distance'],
                         ascent_m=p['ascent'], grade=p['cai_scale'], geometry=module.closed_trace(record)))
    print(f'Destination join: {len(rows)} rows; matching raw trail IDs, no unmatched destinations.')
    eligible = rows
    counts = []
    for label, predicate in [('CAI T/E', lambda r: r['grade'] in ('T', 'E')),
                              ('whole hike <= 8 km', lambda r: r['hike_km'] <= 8),
                              ('ascent <= 400 m', lambda r: r['ascent_m'] <= 400),
                              ('road <= 26 km', lambda r: r['road_km'] <= 26)]:
        before = len(eligible)
        eligible = [r for r in eligible if predicate(r)]
        message = f'{label}: {len(eligible)} remain of {before}.'
        counts.append(message)
        print(message)
    assert {r['id'] for r in eligible} == {'12496778', '12252749'}
    assert f'Confirmed matches before shortlisting: {len(eligible)}.' in run.stdout
    expected_order = [r['name'] for r in sorted(eligible, key=lambda r: r['road_km'])[:3]]
    actual_order = [line[2:].split(' · CAI')[0] for line in run.stdout.splitlines() if line.startswith('- ')]
    assert actual_order == expected_order
    audit = dict(command=command, handoff='results/session_4/bergamo-handoff/request-summary.md',
                 routing='results/session_3/guided/04c_routing_evidence.json',
                 weather='results/session_3/guided/05_weather_evidence.json',
                 choices=['Only the road cap changes; retain all other named handoff settings.',
                          'Inclusive limits on unrounded measurements; rank by road distance.',
                          'Verify complete cycles retaining edge multiplicity; use loop totals once.',
                          'Saved evidence only; forecast applies only to its matching trail and date.'],
                 filter_counts=counts, candidates=rows, confirmed_count=len(eligible),
                 eligible_ids=sorted(r['id'] for r in eligible), displayed_order=actual_order,
                 membership_check='passed', order_check='passed',
                 model_calls=[], randomness='none')
    (OUT / 'audit.json').write_text(json.dumps(audit, indent=2) + '\n')


if __name__ == '__main__':
    main()
