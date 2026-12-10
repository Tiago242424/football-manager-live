#!/usr/bin/env python3
"""Build the real-names mod (mods/realnames.json) from the Transfermarkt players table.

Source: players.csv(.gz) from github.com/dcaribou/transfermarkt-datasets
(download link in that repo's README: .../data/players.csv.gz).

Usage:  python3 tools/build_realmod.py players.csv.gz [mods/realnames.json]

Only names, position group, market value, citizenship and age go into the mod: no photos, no image URLs,
no EA ratings. The game matches names to its own players by position and strength, so squads stay level.
"""
import csv, gzip, io, json, os, sys, datetime

PER_GROUP = {"GK": 700, "DEF": 2600, "MID": 2600, "ATT": 1800}   # enough for 5 worlds' worth of distinct ranks plus free agents
YOUNG = 500
GROUP = {"Goalkeeper": "GK", "Defender": "DEF", "Midfield": "MID", "Attack": "ATT"}

def rows(path):
    raw = open(path, "rb").read()
    if path.endswith(".gz"): raw = gzip.decompress(raw)
    return csv.DictReader(io.StringIO(raw.decode("utf-8")))

POS2 = {"Goalkeeper": "GK", "Centre-Back": "DEF", "Left-Back": "DEF", "Right-Back": "DEF", "Defender": "DEF", "Defensive Midfield": "MID", "Central Midfield": "MID",
        "Attacking Midfield": "MID", "Left Midfield": "MID", "Right Midfield": "MID", "Midfielder": "MID", "Left Winger": "ATT", "Right Winger": "ATT",
        "Centre-Forward": "ATT", "Second Striker": "ATT", "Striker": "ATT"}

def from_transfers(folder):
    """github.com/eordo/transfermarkt-data: one CSV of transfers per league and season. Keeps each player's latest record (2021 on)."""
    import glob, os
    last = {}
    for f in sorted(glob.glob(os.path.join(folder, "*", "20*.csv"))):
        yr = int(os.path.basename(f)[:4])
        if yr < 2021: continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            g = POS2.get(r.get("position", "")); mv = r.get("market_value") or ""
            if not g or not mv or not r.get("player_name"): continue
            try: v = int(float(mv)); age = int(float(r["age"])) + (datetime.date.today().year - yr)
            except ValueError: continue
            last[r["player_id"]] = {"n": r["player_name"].strip(), "g": g, "v": v, "nat": r.get("nationality", "").strip(), "age": age, "_s": yr}
    return list(last.values())

def main():
    src = sys.argv[1]
    if os.path.isdir(src): return finish(from_transfers(src), sys.argv[2] if len(sys.argv) > 2 else "mods/realnames.json", "eordo/transfermarkt-data (Transfermarkt)")
    out = sys.argv[2] if len(sys.argv) > 2 else "mods/realnames.json"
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
    finish([p for p in data if p["_s"] >= latest - 1], out, "Transfermarkt via dcaribou/transfermarkt-datasets")

def finish(data, out, source):
    today = datetime.date.today()
    active = [p for p in data if 16 <= (p["age"] or 25) <= 38]   # players still playing
    seen, players = set(), []
    for g, k in PER_GROUP.items():
        L = sorted((p for p in active if p["g"] == g), key=lambda p: (-p["v"], p["n"]))
        n = 0
        for p in L:
            if p["n"] in seen: continue
            seen.add(p["n"]); players.append({x: p[x] for x in ("n", "g", "v", "nat", "age")}); n += 1
            if n >= k: break
    for g in PER_GROUP:   # plus the best young players (21 and under) for wonderkids and academy graduates
        n = 0
        for p in sorted((p for p in active if p["g"] == g and p["age"] and p["age"] <= 21), key=lambda p: (-p["v"], p["n"])):
            if p["n"] in seen: continue
            seen.add(p["n"]); players.append({x: p[x] for x in ("n", "g", "v", "nat", "age")}); n += 1
            if n >= YOUNG: break
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pt_clubs
    clubs = [{"n": n, "s": s3, "a": a, "b": b} for n, s3, a, b in pt_clubs.CLUBS]
    mod = {"format": "fml-realnames", "version": 1, "clubs": clubs, "groups": pt_clubs.GROUPS, "name": "Real names " + today.isoformat(), "source": source, "players": players}
    with open(out, "w", encoding="utf-8") as f: json.dump(mod, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(players)} players -> {out}")

if __name__ == "__main__":
    main()
