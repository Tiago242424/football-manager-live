# A synthetic "fml-realnames" name file (fake names only) for the tests, now that mods/realnames.json is no longer bundled.
# Usage: from synth_realnames import make; path = make()
import json, random
SY = ["ka", "lo", "mi", "ra", "to", "vu", "ne", "si", "de", "ba", "zo", "pe", "ru", "fa", "go"]
def make(path="/tmp/fml_synth_realnames.json", n=5200):
    rd = random.Random(11); names = set(); P = []
    G = ["GK"] * 7 + ["DEF"] * 18 + ["MID"] * 18 + ["ATT"] * 14
    while len(P) < n:
        nm = (rd.choice(SY) + rd.choice(SY)).title() + " " + (rd.choice(SY) + rd.choice(SY) + rd.choice(SY)).title()
        if nm in names: continue
        names.add(nm); P.append({"n": nm, "g": G[len(P) % len(G)], "v": rd.randint(1, 900) * 10000, "nat": "PT", "age": rd.randint(17, 35)})
    clubs = [{"n": "Clube Sintetico %02d" % i, "s": "S%02d" % i, "a": "#c8102e", "b": "#ffffff"} for i in range(18)]
    json.dump({"format": "fml-realnames", "version": 1, "name": "Synthetic names", "clubs": clubs, "groups": ["Liga Sintetica", "Group B", "Group C", "Group D", "Group E"], "players": P}, open(path, "w"))
    return path
if __name__ == "__main__": print(make())
