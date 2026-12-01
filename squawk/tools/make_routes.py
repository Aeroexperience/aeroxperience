"""Build Squawk's real-flight database from Virtual Radar Server standing data (CC0).

    git clone --depth 1 https://github.com/vradarserver/standing-data.git
    python3 make_routes.py standing-data ../data/flights

Output:
  flights/airports.json   ICAO -> [name, lat, lon, iata]  (only airports that have routes)
  flights/airlines.json   ICAO -> [name, iata]
  flights/dep/KCLT.json   every flight seen leaving that airport: [["AAL1221","KJFK"], ...]
  flights/arr/LPMA.json   every flight seen arriving there: [["TAP1689","LPPT"], ...] (for connections)
Multi-stop flights (A-B-C) are split into legs A-B and B-C under the same flight number.
"""
import csv, glob, json, os, sys
from collections import defaultdict

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out + '/dep', exist_ok=True); os.makedirs(out + '/arr', exist_ok=True)

def rows(pattern):
    for f in sorted(glob.glob(pattern)):
        with open(f, encoding='utf-8-sig', newline='') as fh:
            yield from csv.DictReader(fh)

dep = defaultdict(list); arr = defaultdict(list); seen = set(); used = set()
for r in rows(src + '/routes/schema-01/*/*.csv'):
    cs = (r.get('Callsign') or '').strip().upper()
    codes = [c.strip().upper() for c in (r.get('AirportCodes') or '').split('-') if c.strip()]
    if not cs or len(codes) < 2: continue
    for a, b in zip(codes, codes[1:]):
        if len(a) != 4 or len(b) != 4 or a == b: continue
        k = (cs, a, b)
        if k in seen: continue
        seen.add(k); dep[a].append([cs, b]); arr[b].append([cs, a]); used.update((a, b))

for folder, idx in (('dep', dep), ('arr', arr)):
    for a, lst in idx.items():
        if not a.isalnum(): continue
        with open(f'{out}/{folder}/{a}.json', 'w') as fh: json.dump(sorted(lst, key=lambda x: (x[1], x[0])), fh, separators=(',', ':'))

aps = {}
for r in rows(src + '/airports/schema-01/*/*.csv'):
    icao = (r.get('ICAO') or r.get('Code') or '').strip().upper()
    if icao in used and r.get('Latitude'):
        try: aps[icao] = [r['Name'], round(float(r['Latitude']), 4), round(float(r['Longitude']), 4), r.get('IATA') or '']
        except ValueError: pass
with open(out + '/airports.json', 'w') as fh: json.dump(aps, fh, separators=(',', ':'))

als = {}
for r in rows(src + '/airlines/schema-01/*.csv'):
    icao = (r.get('ICAO') or '').strip().upper()
    if icao: als[icao] = [r['Name'], r.get('IATA') or '']
with open(out + '/airlines.json', 'w') as fh: json.dump(als, fh, separators=(',', ':'))

print(f'{len(seen)} legs, {len(dep)} departure airports, {len(aps)} airports, {len(als)} airlines')
