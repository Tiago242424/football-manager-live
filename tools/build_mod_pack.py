#!/usr/bin/env python3
"""Build a real-names mod pack (mods/<id>/manifest.json, clubs.json, players.json) from open data.

Source: the Wikidata-derived dataset published by github.com/marcocosta97/istintopuro
(site/data/packs/<cc>/ and site/data/index.json). Its data is Wikidata (CC0) with career
totals filled from English Wikipedia infoboxes (CC BY-SA 4.0); see mods/SOURCES.md.
Only facts are taken: name, birth year, nationality, goalkeeper flag, clubs, years,
appearances and goals. The dataset's photo column is never read.

Usage:
  git clone --depth 1 --filter=blob:none --sparse https://github.com/marcocosta97/istintopuro /tmp/ip
  git -C /tmp/ip sparse-checkout set site/data/packs/pt site/data/index.json
  python3 tools/build_mod_pack.py /tmp/ip/site/data pt mods/liga-portugal

Ratings are our own (mods/ratings.md). No Football Manager, EA/FIFA or Transfermarkt numbers.
"""
import glob, hashlib, json, math, os, sys

YEAR = 2026          # the season the squads describe (2026-27)
Y0 = 1850            # the dataset's year offset in years/<club>.json
SQUAD = 24           # players kept per club (the game needs 18+)

# Game-facing club identity: name, 3-letter short, kit colours (club colours are facts, not logos).
CLUBS = {
    "pt": [
        ("Q131499", "SL Benfica", "BEN", "#c8102e", "#ffffff", 86),
        ("Q128446", "FC Porto", "POR", "#0047ab", "#ffffff", 86),
        ("Q75729", "Sporting CP", "SCP", "#006b3f", "#ffffff", 86),
        ("Q75684", "SC Braga", "BRA", "#c8102e", "#ffffff", 80),
        ("Q223450", "Vitória SC", "VSC", "#ffffff", "#111111", 76),
        ("Q1387105", "FC Famalicão", "FAM", "#0047ab", "#ffffff", 74),
        ("Q740637", "Santa Clara", "SCL", "#c8102e", "#ffffff", 73),
        ("Q634829", "Estoril Praia", "EST", "#f2c800", "#0047ab", 73),
        ("Q926438", "Gil Vicente", "GIL", "#c8102e", "#0047ab", 73),
        ("Q1346314", "Moreirense", "MOR", "#006b3f", "#ffffff", 72),
        ("Q622432", "Rio Ave", "RAV", "#006b3f", "#ffffff", 72),
        ("Q1046440", "Casa Pia", "CPI", "#111111", "#ffffff", 72),
        ("Q1386869", "FC Arouca", "ARO", "#f2c800", "#0047ab", 71),
        ("Q838134", "Estrela da Amadora", "EAM", "#c8102e", "#006b3f", 70),
        ("Q216459", "CD Nacional", "NAC", "#111111", "#ffffff", 70),
        ("Q1386850", "FC Alverca", "ALV", "#c8102e", "#ffffff", 70),
        ("Q216503", "Marítimo", "MAR", "#006b3f", "#c8102e", 69),
        ("Q2410944", "Académico de Viseu", "VIS", "#111111", "#ffffff", 68),
    ]
}
TIER1_MASK = 0b0101010101   # core leagues 0,2,4,6,8 = the five top divisions

def h(s): return int(hashlib.sha1(s.encode()).hexdigest()[:8], 16)

def load(path): return json.load(open(path, encoding="utf-8"))

def ids_of(post):
    out, s = [], 0
    for k, g in enumerate(post): s = g if k == 0 else s + g; out.append(s)
    return out

def clamp(v, lo, hi): return max(lo, min(hi, v))

def age_curve(age):
    """multiplier on ability around a peak at 27: young players and veterans lose a little."""
    if age <= 27: return 1 - 0.022 * (27 - age)
    return 1 - 0.018 * (age - 30) if age > 30 else 1.0

def rate(apps, goals, gk, group, strong_apps, club_lvl, age):
    """Our own 1-100 rating from open career facts. Documented in mods/ratings.md."""
    exp = 18 * math.log10(1 + max(0, apps)) / math.log10(501)          # 0..18 for 0..500 apps
    big = 10 * math.log10(1 + max(0, strong_apps)) / math.log10(201)   # 0..10 for 0..200 apps in a top-5 league
    gpg = goals / apps if apps >= 10 else 0
    out = {"ATT": 22 * min(gpg, .6) / .6, "MID": 14 * min(gpg, .3) / .3, "DEF": 6 * min(gpg, .1) / .1, "GK": 0}[group]
    base = 0.55 * club_lvl + exp + big + out * 0.5
    r = base * age_curve(age)
    return int(round(clamp(r, 1, 99)))

def group_of(gk, apps, goals):
    if gk: return "GK"
    if apps < 15: return None
    g = goals / apps
    return "ATT" if g >= .22 else "MID" if g >= .07 else "DEF"

POS = {"GK": ["GK"], "DEF": ["CB", "CB", "LB", "RB", "CB", "LB", "RB", "CB"], "MID": ["CM", "DM", "CM", "AM", "CM", "DM", "AM", "CM"], "ATT": ["ST", "LW", "RW", "ST", "LW", "RW"]}
# attribute templates (offsets from the rating) for the game's attribute set; card stats come from these
TPL = {
    "GK":  {"kee": 4, "pas": -18, "hea": -16, "pac": -20, "sta": -14, "sho": -40, "dri": -30, "tac": -30},
    "DEF": {"kee": -60, "pas": -6, "hea": 3, "pac": -3, "sta": 0, "sho": -18, "dri": -10, "tac": 5},
    "MID": {"kee": -60, "pas": 5, "hea": -8, "pac": -2, "sta": 3, "sho": -4, "dri": 2, "tac": -6},
    "ATT": {"kee": -60, "pas": -2, "hea": -4, "pac": 4, "sta": -4, "sho": 6, "dri": 4, "tac": -24},
}
SKIN = 10; HAIR = 12; HAIRC = 8; BEARD = 6

def face(qid):
    """generated, non-photographic avatar spec from a hash only (no likeness is attempted)."""
    x = h("face" + str(qid))
    return {"sk": x % SKIN, "hs": (x >> 4) % HAIR, "hc": (x >> 8) % HAIRC, "bd": (x >> 12) % BEARD if (x >> 16) % 3 else 0, "ey": (x >> 18) % 4}

def attrs(r, group, qid):
    out = {}
    for k, off in TPL[group].items():
        j = (h(qid + k) % 9) - 4
        out[k] = int(clamp(r + off + j, 1, 99))
    return out

def main():
    root, cc, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    pack = load(os.path.join(root, "packs", cc, "index.json"))
    core = load(os.path.join(root, "index.json"))
    strong = {c[0] for c in core["clubs"] if c[2] & TIER1_MASK}
    careers = {}
    for f in glob.glob(os.path.join(root, "packs", cc, "career", "*.json")): careers.update(load(f))
    P = pack["players"]; byq = {c[3]: i for i, c in enumerate(pack["clubs"])}
    clubs_out, players_out, used = [], [], set()
    for ci, (q, name, short, a, b, lvl) in enumerate(CLUBS[cc]):
        i = byq[q]; ids = ids_of(pack["postings"][i]); yrs = load(os.path.join(root, "packs", cc, "years", q + ".json"))
        apps_here, goals_here = pack["apps"][i], pack["goals"][i]
        cur, legends = [], []
        for k, pid in enumerate(ids):
            row = P[pid]; qid, nm, by, nat, gk = "Q%d" % row[0], row[2], row[3], row[4], row[6]
            car = careers.get(str(row[0]), [row[0], []])[1]
            tot_a = sum(max(0, s[3] or 0) for s in car if len(s) > 3 and s[3] is not None)
            tot_g = sum(max(0, s[4] or 0) for s in car if len(s) > 4 and s[4] is not None)
            big = sum(max(0, s[3] or 0) for s in car if s[0] in strong and s[3] is not None)
            if tot_a <= 0: tot_a, tot_g = max(0, apps_here[k]), max(0, goals_here[k])
            last_any = max([s[2] or s[1] or 0 for s in car] + [0])
            sp = yrs[k] if k < len(yrs) else []
            if sp and max(sp) + Y0 >= YEAR and by and YEAR - by <= 38:
                age = YEAR - by; g = group_of(gk, tot_a, tot_g) or ("MID" if age <= 21 else None)
                if not g: continue
                cur.append({"q": qid, "n": nm, "age": age, "nat": nat.split(",")[0], "g": g, "apps": tot_a, "gls": tot_g, "big": big})
            elif by and by <= 1984 and apps_here[k] >= 60 and last_any and last_any <= YEAR - 4:
                legends.append({"q": qid, "n": nm, "by": by, "nat": nat.split(",")[0], "gk": gk, "apps": apps_here[k], "gls": max(0, goals_here[k]), "tot": tot_a, "totg": tot_g, "big": big})
        for p in cur: p["r"] = rate(p["apps"], p["gls"], p["g"] == "GK", p["g"], p["big"], lvl, p["age"])
        cur.sort(key=lambda p: (-p["r"], p["n"]))
        need = {"GK": 3, "DEF": 8, "MID": 7, "ATT": 5}; pick = []
        for g, n in need.items(): pick += [p for p in cur if p["g"] == g][:n]
        rest = [p for p in cur if p not in pick]; pick += rest[:max(0, SQUAD - len(pick))]
        pick = [p for p in pick if p["q"] not in used]
        posn = {g: 0 for g in POS}
        for p in sorted(pick, key=lambda p: -p["r"]):
            used.add(p["q"]); L = POS[p["g"]]; pos = L[posn[p["g"]] % len(L)]; posn[p["g"]] += 1
            players_out.append({"id": p["q"], "club": short, "n": p["n"], "age": p["age"], "nat": p["nat"], "g": p["g"], "pos": pos, "r": p["r"],
                                "a": attrs(p["r"], p["g"], p["q"]), "face": face(p["q"]), "src": {"apps": p["apps"], "gls": p["gls"], "top5": p["big"]}})
        legends.sort(key=lambda p: (-p["apps"], p["n"]))
        L = legends[0] if legends else None
        leg = None
        if L:
            g = "GK" if L["gk"] else (group_of(False, L["tot"] or L["apps"], L["totg"] or L["gls"]) or "MID")
            r = clamp(rate(L["tot"] or L["apps"], L["totg"] or L["gls"], g == "GK", g, L["big"], lvl, 27) + 4, 1, 99)
            leg = {"id": L["q"], "n": L["n"], "born": L["by"], "nat": L["nat"], "g": g, "pos": POS[g][0], "r": int(r), "peak": 27, "a": attrs(int(r), g, L["q"]),
                   "face": face(L["q"]), "src": {"club_apps": L["apps"], "club_gls": L["gls"]}}
        clubs_out.append({"id": q, "n": name, "s": short, "a": a, "b": b, "lvl": lvl, "legend": leg})
    man = {"format": "fml-mod", "id": "liga-portugal" if cc == "pt" else cc, "version": "2026.12.1", "name": "Liga Portugal 2026-27 (real names)",
           "season": "2026-27", "groups": ["Liga Portugal", "Group B", "Group C", "Group D", "Group E"],
           "licence": "Data: CC BY-SA 4.0 (Wikidata CC0 + English Wikipedia facts). Ratings: our own formula. See mods/SOURCES.md.",
           "files": {"clubs": "clubs.json", "players": "players.json", "overrides": "overrides.json"}}
    os.makedirs(outdir, exist_ok=True)
    dump = lambda f, o: open(os.path.join(outdir, f), "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n")
    dump("manifest.json", man); dump("clubs.json", clubs_out); dump("players.json", players_out)
    ov = os.path.join(outdir, "overrides.json")
    if not os.path.exists(ov): open(ov, "w").write('{\n  "_help": "Hand edits by the mates. Keys are player ids (Wikidata QIDs). Any of: n, pos, r, a {sho,pas,tac,hea,pac,sta,dri,kee}, face {sk,hs,hc,bd}.",\n  "players": {}\n}\n')
    from collections import Counter
    print(len(clubs_out), "clubs,", len(players_out), "players;", dict(Counter(p["club"] for p in players_out)))
    print("legends:", [(c["s"], c["legend"] and c["legend"]["n"]) for c in clubs_out])

if __name__ == "__main__": main()
