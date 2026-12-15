#!/usr/bin/env python3
"""Build a real-names mod pack (mods/<id>/manifest.json, clubs.json, players.json) from open data.

Source: the Wikidata-derived dataset published by github.com/marcocosta97/istintopuro
(site/data/packs/<cc>/ and site/data/index.json). Its data is Wikidata (CC0) with career
totals filled from English Wikipedia infoboxes (CC BY-SA 4.0); see mods/SOURCES.md.
Only facts are taken: name, birth year, nationality, goalkeeper flag, clubs, years,
appearances and goals. The dataset's photo column is never read.

Usage:
  git clone --depth 1 --filter=blob:none --sparse https://github.com/marcocosta97/istintopuro /tmp/ip
  git -C /tmp/ip sparse-checkout set --no-cone /site/data
  python3 tools/build_mod_pack.py /tmp/ip/site/data pt mods/liga-portugal
  python3 tools/build_mod_pack.py /tmp/ip/site/data en mods/premier-league     # also es, de, it, fr
  python3 tools/build_mod_pack.py /tmp/ip/site/data all mods                  # every league
  optional: --p413 positions.json   {"Q123": ["centre-back", ...]}  Wikidata P413 labels per player QID

Portugal comes from the country pack (packs/pt); England, Spain, Germany, Italy and France come from the
core dataset (index.json, years/<club index>.json, career/<player id % nshards>.json).
Positions: the extract carries P413 only as a goalkeeper flag (its `gks` column), so outfield positions use
P413 labels when a --p413 file is given and otherwise the goals-per-game heuristic in mods/ratings.md.

Ratings are our own (mods/ratings.md). No Football Manager, EA/FIFA or Transfermarkt numbers.
"""
import glob, hashlib, json, math, os, sys

YEAR = 2026          # the season the squads describe (2026-27)
Y0 = 1850            # the dataset's year offset in years/<club>.json
SQUAD = 40           # every current real player is kept (cap 40); the game seats up to 25 a club (its squad limit), see mods/ratings.md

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
# Game-facing club identity per league: QID -> (display name, 3-letter short, colour a, colour b, level 68-88)
META = {
 "en": ("premier-league", "Premier League 2026-27", 4, [
  ("Q50602","Manchester City","MCI","#6cabdd","#ffffff",88),("Q9617","Arsenal","ARS","#ef0107","#ffffff",88),("Q1130849","Liverpool","LIV","#c8102e","#ffffff",88),
  ("Q9616","Chelsea","CHE","#034694","#ffffff",85),("Q18656","Manchester United","MUN","#da291c","#111111",84),("Q18716","Newcastle United","NEW","#111111","#ffffff",84),
  ("Q18741","Tottenham Hotspur","TOT","#ffffff","#132257",83),("Q18711","Aston Villa","AVL","#670e36","#95bfe5",83),("Q19453","Brighton and Hove Albion","BHA","#0057b8","#ffffff",81),
  ("Q19467","Crystal Palace","CRY","#1b458f","#c4122e",80),("Q19490","Nottingham Forest","NFO","#dd0000","#ffffff",80),("Q19571","Brentford","BRE","#e30613","#ffffff",79),
  ("Q18708","Fulham","FUL","#ffffff","#111111",79),("Q19568","AFC Bournemouth","BOU","#da291c","#111111",79),("Q5794","Everton","EVE","#003399","#ffffff",79),
  ("Q1128631","Leeds United","LEE","#ffffff","#1d428a",77),("Q18739","Sunderland","SUN","#eb172b","#ffffff",76),("Q9653","Ipswich Town","IPS","#0044a9","#ffffff",75),
  ("Q19580","Coventry City","COV","#87cefa","#ffffff",74),("Q19477","Hull City","HUL","#f5a12d","#111111",74)]),
 "es": ("la-liga", "La Liga 2026-27", 2, [
  ("Q8682","Real Madrid","RMA","#ffffff","#febe10",88),("Q7156","FC Barcelona","BAR","#a50044","#004d98",88),("Q8701","Atlético Madrid","ATM","#cb3524","#ffffff",85),
  ("Q8687","Athletic Club","ATH","#ee2523","#ffffff",82),("Q12297","Villarreal","VIL","#ffe667","#005187",82),("Q8723","Real Betis","BET","#0bb363","#ffffff",81),
  ("Q10315","Real Sociedad","RSO","#0067b1","#ffffff",80),("Q10329","Sevilla","SEV","#ffffff","#d4021d",79),("Q8749","Celta de Vigo","CEL","#8ac3ee","#ffffff",78),
  ("Q10333","Valencia","VAL","#ffffff","#111111",78),("Q10286","Osasuna","OSA","#d91a21","#0a346f",77),("Q10300","Rayo Vallecano","RAY","#ffffff","#e53027",77),
  ("Q8780","Espanyol","ESP","#007fc8","#ffffff",76),("Q8806","Getafe","GET","#005999","#ffffff",76),("Q223620","Deportivo Alavés","ALA","#0761af","#ffffff",75),
  ("Q8823","Levante","LEV","#004d98","#a50044",74),("Q10512","Elche","ELC","#ffffff","#05642c",74),("Q8857","Málaga","MAL","#0080c8","#ffffff",73),
  ("Q8760","Deportivo La Coruña","DEP","#0047ab","#ffffff",73),("Q12236","Racing Santander","RAC","#006b3f","#ffffff",72)]),
 "de": ("bundesliga", "Bundesliga 2026-27", 8, [
  ("Q15789","Bayern München","FCB","#dc052d","#ffffff",88),("Q104761","Bayer Leverkusen","B04","#e32221","#111111",85),("Q41420","Borussia Dortmund","BVB","#fde100","#111111",85),
  ("Q702455","RB Leipzig","RBL","#ffffff","#dd0741",83),("Q4512","VfB Stuttgart","VFB","#ffffff","#e32219",82),("Q38245","Eintracht Frankfurt","SGE","#e1000f","#111111",82),
  ("Q106394","SC Freiburg","SCF","#111111","#ffffff",80),("Q22707","TSG Hoffenheim","TSG","#1c63b7","#ffffff",79),("Q51976","Werder Bremen","SVW","#1d9053","#ffffff",78),
  ("Q101959","Borussia Mönchengladbach","BMG","#ffffff","#111111",78),("Q105254","Mainz 05","M05","#c3141e","#ffffff",77),("Q15755","FC Augsburg","FCA","#ba3733","#46714d",77),
  ("Q141971","Union Berlin","FCU","#eb1923","#ffffff",77),("Q51974","Hamburger SV","HSV","#ffffff","#0a3f86",76),("Q104770","1. FC Köln","KOE","#ffffff","#ed1c24",76),
  ("Q32494","Schalke 04","S04","#004d9d","#ffffff",75),("Q160532","SC Paderborn","SCP","#111111","#0047ab",73),("Q692691","SV Elversberg","SVE","#ffffff","#111111",72)]),
 "it": ("serie-a", "Serie A 2026-27", 0, [
  ("Q631","Inter","INT","#0068a8","#111111",87),("Q2641","Napoli","NAP","#12a0d7","#ffffff",86),("Q1422","Juventus","JUV","#ffffff","#111111",85),
  ("Q1543","AC Milan","MIL","#fb090b","#111111",85),("Q1886","Atalanta","ATA","#1e71b8","#111111",84),("Q2739","AS Roma","ROM","#8e1f2f","#f0bc42",83),
  ("Q2609","Lazio","LAZ","#87d8f7","#ffffff",82),("Q1893","Bologna","BOL","#a21c26","#1a2f48",81),("Q2052","Fiorentina","FIO","#482e92","#ffffff",80),
  ("Q1120838","Como","COM","#0047ab","#ffffff",79),("Q2768","Torino","TOR","#8a1e03","#ffffff",78),("Q2798","Udinese","UDI","#ffffff","#111111",77),
  ("Q2074","Genoa","GEN","#c8102e","#0a2240",76),("Q2693","Parma","PAR","#f2c800","#0047ab",76),("Q1900","Cagliari","CAG","#c8102e","#0a2240",75),
  ("Q8603","Sassuolo","SAS","#00a752","#111111",75),("Q13391","Lecce","LEC","#f2c800","#c8102e",74),("Q289482","Monza","MON","#c8102e","#ffffff",74),
  ("Q501245","Venezia","VEN","#111111","#f58220",73),("Q845043","Frosinone","FRO","#f2c800","#0047ab",72)]),
 "fr": ("ligue-1", "Ligue 1 2026-27", 6, [
  ("Q483020","Paris Saint-Germain","PSG","#004170","#da291c",88),("Q132885","Olympique de Marseille","OMA","#2faee0","#ffffff",83),("Q180305","AS Monaco","ASM","#e51b22","#ffffff",83),
  ("Q19516","Lille OSC","LIL","#e01e13","#20325f",82),("Q704","Olympique Lyonnais","OLY","#ffffff","#1b3d8f",81),("Q185163","OGC Nice","NIC","#c8102e","#111111",80),
  ("Q191843","RC Lens","RCL","#ffd200","#e30613",80),("Q19509","Stade Rennais","REN","#e13327","#111111",79),("Q218372","Stade Brestois","SBR","#e30613","#ffffff",77),
  ("Q126334","RC Strasbourg","RCS","#0078c1","#ffffff",77),("Q19518","Toulouse FC","TFC","#6a1b9a","#ffffff",76),("Q182876","AJ Auxerre","AJA","#ffffff","#0047ab",74),
  ("Q328658","Le Havre","HAC","#86bce8","#0a2240",74),("Q48911","FC Lorient","FCL","#f58220","#111111",74),("Q845137","Angers SCO","SCO","#111111","#ffffff",73),
  ("Q1051013","Paris FC","PFC","#0a2240","#ffffff",73),("Q501693","ES Troyes AC","ETR","#0047ab","#ffffff",72),("Q210864","Le Mans FC","LMF","#c8102e","#f2c800",71)]),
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

P413 = {  # Wikidata P413 (position played on team) labels -> game position
    "goalkeeper": "GK", "centre-back": "CB", "center back": "CB", "defender": "CB", "sweeper": "CB", "libero": "CB",
    "left-back": "LB", "left back": "LB", "right-back": "RB", "right back": "RB", "full-back": "FB", "wing-back": "FB", "left wing-back": "LB", "right wing-back": "RB",
    "defensive midfielder": "DM", "midfielder": "CM", "central midfielder": "CM", "box-to-box midfielder": "CM", "left midfielder": "LW", "right midfielder": "RW",
    "attacking midfielder": "AM", "playmaker": "AM", "winger": "W", "left winger": "LW", "right winger": "RW",
    "forward": "ST", "striker": "ST", "centre-forward": "ST", "center forward": "ST", "second striker": "ST", "false nine": "ST"}
PGROUP = {"GK": "GK", "CB": "DEF", "LB": "DEF", "RB": "DEF", "FB": "DEF", "DM": "MID", "CM": "MID", "AM": "MID", "LW": "ATT", "RW": "ATT", "W": "ATT", "ST": "ATT"}
NEED = {"GK": 3, "DEF": 8, "MID": 7, "ATT": 5}   # a balanced squad of 23, used to place players the source says little about

def p413_pos(labels):
    """first P413 label we know, as a game position (FB / W are sided later)."""
    for l in labels or []:
        p = P413.get(str(l).strip().lower())
        if p: return p
    return None

def sub_pos(g, gpg):
    """outfield position inside a group from goals per game (no P413): see mods/ratings.md."""
    if g == "DEF": return "CB" if gpg < 0.025 else "FB"
    if g == "MID": return "DM" if gpg < 0.10 else "AM" if gpg >= 0.15 else "CM"
    if g == "ATT": return "ST" if gpg >= 0.38 else "W"
    return "GK"

def side(pos, counts):
    """sided positions alternate left/right inside a club so a squad gets both flanks."""
    if pos == "FB": pos = "LB" if counts.get("LB", 0) <= counts.get("RB", 0) else "RB"
    elif pos == "W": pos = "LW" if counts.get("LW", 0) <= counts.get("RW", 0) else "RW"
    counts[pos] = counts.get(pos, 0) + 1
    return pos

def source(root, cc):
    """-> (strong club names, clubs[{q, rows:[(qid, name, born, nat, gk, apps_here, goals_here, career spells, years)]}] by club QID)"""
    core = load(os.path.join(root, "index.json"))
    strong = {c[0] for c in core["clubs"] if c[2] & TIER1_MASK}
    out = {}
    if cc == "pt":
        pack = load(os.path.join(root, "packs", cc, "index.json")); careers = {}
        for f in glob.glob(os.path.join(root, "packs", cc, "career", "*.json")): careers.update(load(f))
        P = pack["players"]
        for i, c in enumerate(pack["clubs"]):
            q = c[3]; fy = os.path.join(root, "packs", cc, "years", q + ".json")
            if not os.path.exists(fy): continue
            yrs = load(fy); rows = []
            for k, pid in enumerate(ids_of(pack["postings"][i])):
                row = P[pid]
                rows.append(("Q%d" % row[0], row[2], row[3], row[4], row[6], pack["apps"][i][k], pack["goals"][i][k], careers.get(str(row[0]), [row[0], []])[1], yrs[k] if k < len(yrs) else []))
            out[q] = rows
        return strong, out
    gks = set(ids_of(core["gks"])); shards = {}
    def career(pid):
        s = pid % core["nshards"]
        if s not in shards: shards[s] = load(os.path.join(root, "career", "%d.json" % s))
        return shards[s].get(str(pid), [0, []])
    want = {m[0] for m in META[cc][3]}
    for i, c in enumerate(core["clubs"]):
        if c[3] not in want: continue
        yrs = load(os.path.join(root, "years", "%d.json" % i)); rows = []
        for k, pid in enumerate(ids_of(core["postings"][i])):
            q, car = career(pid)
            rows.append(("Q%d" % q if q else "P%d" % pid, core["names"][pid], core["births"][pid], core["nats"][pid], 1 if pid in gks else 0, core["apps"][i][k], core["goals"][i][k], car, yrs[k] if k < len(yrs) else []))
        out[c[3]] = rows
    return strong, out

def build(root, cc, outdir, p413):
    strong, data = source(root, cc)
    if cc == "pt": pid_, title, groups0, clubs = "liga-portugal", "Liga Portugal 2026-27 (real names)", "Liga Portugal", CLUBS["pt"]
    else: pid_, title, _, clubs = META[cc]; groups0 = title.replace(" 2026-27", ""); title += " (real names)"
    clubs_out, players_out, used, stats = [], [], set(), {"p413": 0, "gpg": 0, "fill": 0, "gk": 0}
    for ci, (q, name, short, a, b, lvl) in enumerate(clubs):
        rows = data.get(q)
        if rows is None: raise SystemExit("club %s (%s) is not in the extract" % (q, name))
        cur, legends = [], []
        for (qid, nm, by, nat, gk, ah, gh, car, sp) in rows:
            tot_a = sum(max(0, s[3] or 0) for s in car if len(s) > 3 and s[3] is not None)
            tot_g = sum(max(0, s[4] or 0) for s in car if len(s) > 4 and s[4] is not None)
            big = sum(max(0, s[3] or 0) for s in car if s[0] in strong and s[3] is not None)
            if tot_a <= 0: tot_a, tot_g = max(0, ah), max(0, gh)
            last_any = max([s[2] or s[1] or 0 for s in car] + [0])
            nat = (nat or "").split(",")[0]
            if sp and max(sp) + Y0 >= YEAR and by and 15 <= YEAR - by <= 38:
                if qid in used: continue
                pos = "GK" if gk else p413_pos(p413.get(qid))
                if pos and pos != "GK" and gk: pos = "GK"
                src_ = "gk" if gk else "p413" if pos else None
                g = PGROUP[pos] if pos else group_of(False, tot_a, tot_g)
                if g and not pos: pos, src_ = sub_pos(g, tot_g / tot_a if tot_a else 0), "gpg"
                cur.append({"q": qid, "n": nm, "age": YEAR - by, "nat": nat, "g": g, "pos": pos, "ps": src_, "apps": tot_a, "gls": tot_g, "big": big})
            elif by and by <= 1984 and ah >= 60 and last_any and last_any <= YEAR - 4:
                legends.append({"q": qid, "n": nm, "by": by, "nat": nat, "gk": gk, "apps": ah, "gls": max(0, gh), "tot": tot_a, "totg": tot_g, "big": big})
        # players the source says little about (under 15 games, no P413) fill the group the squad is shortest of
        have = {g: sum(1 for p in cur if p["g"] == g) for g in NEED}
        for p in sorted([p for p in cur if not p["g"]], key=lambda p: (-p["apps"], p["q"])):
            g = min(("DEF", "MID", "ATT"), key=lambda g: (have[g] / NEED[g], g)); have[g] += 1
            p["g"], p["pos"], p["ps"] = g, {"DEF": "FB" if have[g] % 2 else "CB", "MID": "CM", "ATT": "W"}[g], "fill"
        for p in cur: p["r"] = rate(p["apps"], p["gls"], p["g"] == "GK", p["g"], p["big"], lvl, p["age"])
        cur.sort(key=lambda p: (-p["r"], p["n"]))
        pick = cur[:SQUAD]
        counts = {}
        for p in pick:
            used.add(p["q"]); pos = side(p["pos"], counts); stats[p["ps"]] += 1
            players_out.append({"id": p["q"], "club": short, "n": p["n"], "age": p["age"], "nat": p["nat"], "g": p["g"], "pos": pos, "r": p["r"],
                                "a": attrs(p["r"], p["g"], p["q"]), "face": face(p["q"]), "src": {"apps": p["apps"], "gls": p["gls"], "top5": p["big"], "pos": p["ps"]}})
        legends.sort(key=lambda p: (-p["apps"], p["n"]))
        L = legends[0] if legends else None
        leg = None
        if L:
            ca, cg = L["tot"] or L["apps"], L["totg"] or L["gls"]
            lp = "GK" if L["gk"] else p413_pos(p413.get(L["q"]))
            g = "GK" if L["gk"] else PGROUP[lp] if lp else (group_of(False, ca, cg) or "MID")
            pos = side(lp or sub_pos(g, cg / ca if ca else 0), {})
            r = clamp(rate(ca, cg, g == "GK", g, L["big"], lvl, 27) + 4, 1, 99)   # rated at his peak (27) from his whole career
            leg = {"id": L["q"], "n": L["n"], "born": L["by"], "nat": L["nat"], "g": g, "pos": pos, "r": int(r), "peak": 27, "a": attrs(int(r), g, L["q"]),
                   "face": face(L["q"]), "src": {"club_apps": L["apps"], "club_gls": L["gls"], "career_apps": ca, "career_gls": cg}}
        clubs_out.append({"id": q, "n": name, "s": short, "a": a, "b": b, "lvl": lvl, "legend": leg})
    man = {"format": "fml-mod", "id": pid_, "version": "2026.12.2", "name": title, "league": groups0,
           "season": "2026-27", "groups": [groups0, "Group B", "Group C", "Group D", "Group E"],
           "licence": "Data: CC BY-SA 4.0 (Wikidata CC0 + English Wikipedia facts). Ratings: our own formula. See mods/SOURCES.md.",
           "files": {"clubs": "clubs.json", "players": "players.json", "overrides": "overrides.json"}}
    os.makedirs(outdir, exist_ok=True)
    dump = lambda f, o: open(os.path.join(outdir, f), "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n")
    dump("manifest.json", man); dump("clubs.json", clubs_out); dump("players.json", players_out)
    ov = os.path.join(outdir, "overrides.json")
    if not os.path.exists(ov): open(ov, "w").write('{\n  "_help": "Hand edits by the mates. Keys are player ids (Wikidata QIDs). Any of: n, pos, r, a {sho,pas,tac,hea,pac,sta,dri,kee}, face {sk,hs,hc,bd}.",\n  "players": {}\n}\n')
    from collections import Counter
    sz = Counter(p["club"] for p in players_out)
    print(pid_, len(clubs_out), "clubs,", len(players_out), "players; squad sizes", min(sz.values()), "-", max(sz.values()), "; positions from", stats)
    print("  legends:", [(c["s"], c["legend"] and c["legend"]["n"]) for c in clubs_out])
    return man

def main():
    args = sys.argv[1:]; p413 = {}
    if "--p413" in args: k = args.index("--p413"); p413 = load(args[k + 1]); del args[k:k + 2]
    root, cc, outdir = args[0], args[1], args[2]
    if cc == "all":
        for c in ["pt"] + list(META): build(root, c, os.path.join(outdir, "liga-portugal" if c == "pt" else META[c][0]), p413)
    else: build(root, cc, outdir, p413)

if __name__ == "__main__": main()
