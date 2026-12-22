# A synthetic folder with the same shape as Ugandali's mod (docs/research/ugandali-format.md). Every name is made up.
import json, os, random, io
from PIL import Image

SYL1 = ["Bar", "Cor", "Dal", "Fen", "Gil", "Hor", "Jas", "Kor", "Lem", "Mar", "Nor", "Pel", "Ras", "Sol", "Tam", "Vel"]
SYL2 = ["ino", "ado", "ek", "ström", "ova", "ani", "ez", "ley", "etti", "uk"]
ROLES = ["GK", "DC", "DC", "DL", "DR", "DM", "MC", "MC", "AMC", "AML", "AMR", "ST", "ST", "GK", "DC", "WB", "MC", "ML", "MR", "AMC", "ST", "DC"]
VALS = ["pace", "accel", "stamina", "strength", "aerial", "passing", "vision", "crossing", "dribbling", "technique", "finishing", "longShots", "tackling",
        "marking", "offBall", "composure", "aggression", "decisions", "reflexes", "handling", "gkPositioning", "kicking", "freeKick", "penalty"]
CREDITS = {"format": "wlf-mod", "version": 1, "id": "synthetic.test", "name": "Synthetic Mod 2026", "modVersion": "9.9.9", "game": ">=1.4.0", "kinds": ["world", "data", "faces", "logos"],
           "author": "Test Author", "description": "A made-up mod for the tests.\n\nLine two of the description."}

def png(rgb, px=64):
    b = io.BytesIO(); Image.new("RGB", (px, px), rgb).save(b, "PNG"); return b.getvalue()

def make(root):
    rnd = random.Random(7); m = os.path.join(root, "synthmod"); os.makedirs(os.path.join(m, "data"), exist_ok=True); os.makedirs(os.path.join(m, "faces"), exist_ok=True); os.makedirs(os.path.join(m, "logos"), exist_ok=True)
    json.dump(CREDITS, open(os.path.join(m, "wlf-mod.json"), "w"))
    n = lambda: rnd.choice(SYL1) + rnd.choice(SYL2)
    plan = [("ENG", 44), ("POR", 18)]; squads, AP, VAL, WAG, clubs, worldp, faces = {}, {}, {}, {}, {}, {}, []
    k = 0
    for cc, cnt in plan:
        for i in range(cnt):
            cid = "c_%08x" % (0xa0000 + k); k += 1; strength = 82 - i * 0.7
            clubs[cid] = {"name": "%s %s FC" % (n(), cc.title()), "shortName": ("%s%02d" % (cc[0], i))[:3].upper(), "primaryColor": "#%06x" % rnd.randrange(1 << 24), "secondaryColor": "#ffffff"}
            L = []
            for j, role in enumerate(ROLES):
                pid = "p_%08x" % (0x100000 + k * 100 + j); r = int(max(40, min(90, strength + rnd.uniform(-8, 6))))
                L.append({"id": pid, "name": "Base Name%d" % j, "firstName": "Base", "lastName": "Name", "nationality": cc if j % 5 else "BRA", "age": 18 + (j * 7) % 17, "position": "GK" if role == "GK" else "DF", "role": role, "teamId": cid, "number": j + 1, "level": 3})
                worldp[pid] = {"name": "%s %s" % (n(), n()), "firstName": "x", "lastName": "y"}
                AP[pid] = {"rating": r, "potential": min(95, r + 5), "abilityProfile": {"version": 2, "values": {v: max(5, min(95, r + rnd.randint(-12, 12))) for v in VALS}, "components": {"heading": r, "jumping": r, "firstTouch": r, "agility": r}}}
                VAL[pid] = 1000 * r * r; WAG[pid] = 50 * r
                if cc == "ENG" and i < 20 and j % 3 != 2: faces.append(pid)
            squads[cid] = L
    first = list(squads)[0]; moved = squads[first][5]["id"]; removed = squads[first][6]["id"]
    add = [{"id": "mod_pl_synth_one", "club": first, "name": "Added Synthplayer", "nationality": "ENG", "age": 20, "position": "FW", "role": "ST", "rating": 77, "potential": 88, "abilities": {v: 70 for v in VALS}}]
    world = {"format": "wlf-world-edits", "version": 7, "clubs": clubs, "leagues": {"nat_eng": {"name": "Synth League One"}, "nat_eng_2": {"name": "Synth League Two"}, "nat_por": {"name": "Synth Liga"}},
             "players": worldp, "squads": {"add": add, "move": [{"player": moved, "to": list(squads)[30]}], "remove": [removed]}, "structure": {}, "cups": {}}
    json.dump(world, open(os.path.join(m, "world.json"), "w"))
    json.dump(squads, open(os.path.join(m, "data/squads.json"), "w"))
    json.dump({"version": 1, "source": "wlf", "complete": True, "players": AP}, open(os.path.join(m, "data/abilityProfiles.json"), "w"))
    json.dump({"version": 1, "currency": "EUR", "values": VAL}, open(os.path.join(m, "data/values.json"), "w"))
    json.dump({"version": 1, "wages": WAG}, open(os.path.join(m, "data/wages.json"), "w"))
    for pid in faces: open(os.path.join(m, "faces", pid + ".png"), "wb").write(png((rnd.randrange(256), 120, 90)))
    for cid in clubs: open(os.path.join(m, "logos", cid + ".png"), "wb").write(png((20, 40, rnd.randrange(256)), 48))
    open(os.path.join(m, "logos", "nat_eng.png"), "wb").write(png((200, 0, 0), 48))
    return m, {"clubs": clubs, "faces": len(faces), "first": first, "moved": moved, "removed": removed, "names": {p: worldp[p]["name"] for p in worldp}}

def crowd(m, n, kb=9):
    """n more players with a face each in the same mod folder (for time and memory): `kb` KB a picture, about what the real ones weigh."""
    im = Image.frombytes("RGB", (120, 150), random.Random(3).randbytes(120 * 150 * 3)); q = 40; b = io.BytesIO(); im.save(b, "WEBP", quality=q)
    while b.tell() < kb * 1000 and q < 95: q += 10; b = io.BytesIO(); im.save(b, "WEBP", quality=q)
    raw = b.getvalue(); f = os.path.join(m, "data/squads.json"); S = json.load(open(f)); cl = list(S); w = json.load(open(os.path.join(m, "world.json"))); A = json.load(open(os.path.join(m, "data/abilityProfiles.json")))
    for k in range(n):
        pid = "p_%08x" % (0x900000 + k); c = cl[k % len(cl)]; S[c].append({"id": pid, "name": "Crowd Synth%d" % k, "nationality": "ENG", "age": 20, "role": ROLES[k % len(ROLES)], "teamId": c}); w["players"][pid] = {"name": "Crowd Synth%d" % k}
        A["players"][pid] = {"rating": 45 + k % 20, "potential": 60, "abilityProfile": {"version": 2, "values": {v: 50 for v in VALS}, "components": {"heading": 50, "jumping": 50, "firstTouch": 50, "agility": 50}}}
        open(os.path.join(m, "faces", pid + ".webp"), "wb").write(raw)
    for p, o in ((f, S), (os.path.join(m, "world.json"), w), (os.path.join(m, "data/abilityProfiles.json"), A)): json.dump(o, open(p, "w"))
    return len(raw)
