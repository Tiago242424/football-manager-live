#!/usr/bin/env python3
"""Build the real-names mod (mods/realnames.json) from the Transfermarkt players table.

Source: players.csv(.gz) from github.com/dcaribou/transfermarkt-datasets
(download link in that repo's README: .../data/players.csv.gz).

Usage:  python3 tools/build_realmod.py players.csv.gz [mods/realnames.json]

Only names, position group, market value, citizenship and age go into the mod: no photos, no image URLs,
no EA ratings. The game matches names to its own players by position and strength, so squads stay level.
"""
import csv, gzip, io, json, sys, datetime

PER_GROUP = {"GK": 700, "DEF": 2600, "MID": 2600, "ATT": 1800}   # enough for 5 worlds' worth of distinct ranks plus free agents
GROUP = {"Goalkeeper": "GK", "Defender": "DEF", "Midfield": "MID", "Attack": "ATT"}

def rows(path):
    raw = open(path, "rb").read()
    if path.endswith(".gz"): raw = gzip.decompress(raw)
    return csv.DictReader(io.StringIO(raw.decode("utf-8")))

def main():
    src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "mods/realnames.json"
    today = datetime.date.today(); latest = 0; data = []
    for r in rows(src):
        g = GROUP.get(r.get("position", "")); v = r.get("market_value_in_eur") or ""
        if not g or not v or not r.get("name"): continue
        try: season = int(r.get("last_season") or 0); value = int(float(v))
        except ValueError: continue
        latest = max(latest, season); age = 0
        dob = (r.get("date_of_birth") or "")[:10]
        if dob:
            try: d = datetime.date.fromisoformat(dob); age = today.year - d.year - ((today.month, today.day) < (d.month, d.day))
            except ValueError: pass
        data.append({"n": r["name"].strip(), "g": g, "v": value, "nat": (r.get("country_of_citizenship") or "").strip(), "age": age, "_s": season})
    active = [p for p in data if p["_s"] >= latest - 1 and 16 <= (p["age"] or 25) <= 40]   # players still playing
    seen, players = set(), []
    for g, k in PER_GROUP.items():
        L = sorted((p for p in active if p["g"] == g), key=lambda p: (-p["v"], p["n"]))
        n = 0
        for p in L:
            if p["n"] in seen: continue
            seen.add(p["n"]); players.append({x: p[x] for x in ("n", "g", "v", "nat", "age")}); n += 1
            if n >= k: break
    mod = {"format": "fml-realnames", "version": 1, "name": "Real names " + today.isoformat(), "source": "Transfermarkt via dcaribou/transfermarkt-datasets", "players": players}
    with open(out, "w", encoding="utf-8") as f: json.dump(mod, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(players)} players -> {out}")

if __name__ == "__main__":
    main()
