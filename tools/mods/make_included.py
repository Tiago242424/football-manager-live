# Writes the mods that ship with the game (mods-included/). Everything in them is made here: invented clubs, our own words, sounds made from numbers, covers drawn in covers.html.
#   python3 tools/mods/make_included.py            JSON and sounds
#   python3 tools/mods/make_included.py covers     covers too (needs Playwright)
import json, os, subprocess, sys, tempfile, wave
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = R + "/mods-included"
def pack(id, man, **files):
    d = f"{OUT}/{id}"; os.makedirs(d, exist_ok=True); m = {"$schema": "../../docs/mod.schema.json", "format": "football-mod", "formatVersion": 1, "id": id}; m.update(man); json.dump(m, open(d + "/mod.json", "w"), ensure_ascii=False, indent=1)
    for n, v in files.items(): json.dump(v, open(f"{d}/{n}.json", "w"), ensure_ascii=False, indent=1)
ME = "The studio"
pack("retro-1978", dict(name="Retro 1978", author=ME, version="1.0", colour="#c65a1e", cover="cover.webp",
  description="Heavy cotton, ribbed collars, one colour of dye and no sponsor on the chest. The score goes up on a board with flaps, the way it did when your grandfather took the tram to the ground.",
  look=dict(kits=dict(sponsor=False, fade=.75, home=dict(model=["crew", "wrap", "crew", "v"], pat=["plain", "stripes", "hoops", "plain", "halves", "sash", "bars"], shoulder="none", side="none", fab="rib", collar="c2", cuffs="c2", num="c2"),
      away=dict(model=["wrap", "crew"], pat=["plain", "plain", "sash", "bars"], shoulder="none", side="none", fab="rib", collar="c2", cuffs="c2", num="c2"), third=dict(model="crew", pat="hoops", shoulder="none", side="none", fab="rib"), gk=dict(model="crew", pat="plain", shoulder="none", side="none", fab="rib"), gk2=dict(model="crew", pat="plain", shoulder="none", side="none", fab="rib")),
    crests=dict(shape=["heater", "roundel", "iberian", "pointed"], pattern=["plain", "halves", "bars", "stripes", "chevron", "plain"], ribbon=False),
    scoreboard=dict(shape="flap", background="#17140f", accent="#d8a441", ink="#f4ead2", name="CANAL DA CIDADE", goal="GOLO", intro="drop")),
  settings=[dict(name="Shirts", options=[dict(name="Washed for years", look=dict(kits=dict(fade=.75))), dict(name="First day of the season", look=dict(kits=dict(fade=0)))])]))
pack("big-crests", dict(name="Big crests", author=ME, version="1.0", colour="#1d4d8f", cover="cover.webp",
  description="Every crest a size up, without the small print. The badge moves to the middle of the shirt, where nobody can miss it.",
  look=dict(kits=dict(bigCrest=True), crests=dict(scale=1.22, words=False)),
  settings=[dict(name="How big", options=[dict(name="Big", look=dict(crests=dict(scale=1.22))), dict(name="Bigger", look=dict(crests=dict(scale=1.4)))])]))
pack("night-league", dict(name="Night league", author=ME, version="1.0", colour="#e8b33a", cover="cover.webp",
  description="Every match under the floodlights, whatever the clock says, with a scoreboard of light bulbs on the television picture.",
  look=dict(match=dict(light="night"), scoreboard=dict(shape="dots", background="#0a0c0e", accent="#ffb52e", ink="#ffcf73", name="LUZES ACESAS", goal="GOLO", intro="fade")),
  settings=[dict(name="Bulbs", options=[dict(name="Amber"), dict(name="White", look=dict(scoreboard=dict(shape="dots", background="#0a0c0e", accent="#f3f6f7", ink="#ffffff", name="LUZES ACESAS", goal="GOLO", intro="fade"))), dict(name="Green", look=dict(scoreboard=dict(shape="dots", background="#0a0c0e", accent="#6fe07a", ink="#a4f0a8", name="LUZES ACESAS", goal="GOLO", intro="fade")))])]))
# ---- a hundred invented clubs, each named after a place in Portugal and something the place is known for. None of them is a real club. ----
W, K = "#ffffff", "#15181c"
T = """Norte|Bragança Muralha|castle|#7a1f2b|#f1e3c0;Chaves Termas|wave|#0f6b6b|#ffffff;Vinhais Castanha|tree|#5b3216|#f0c36a;Miranda Arribas|eagle|#1b1b1b|#d9a520;Montalegre Barroso|bull|#243a73|#ffffff;Pinhão Socalcos|wheat|#6d1a36|#f3e7cf;Lamego Escadaria|bell|#173f8a|#ffffff;Amarante Tâmega|bridge|#0a7a4b|#ffffff;Caminha Foz|boat|#1d6fb8|#ffe27a;Monção Alvarinho|corkoak|#2f7d32|#f7f3d0;Valença Baluarte|keep|#8a1c1c|#ffffff;Esposende Vento|wing|#0f7fb0|#ffffff;Ponte da Barca Lima|arch|#114b5f|#f4d35e;Gerês Lobo|wolf|#2b3a3f|#ffffff;Baião Cinza|torch|#4a4e55|#ff8a3d;Mirandela Azeite|laurel|#4f6b1f|#ffffff;Vimioso Pombal|wing|#7b4b94|#ffffff;Freixo Amendoeira|rose|#c2477a|#ffffff;Régua Rabelo|caravel|#8c2f39|#f6d8ae;Melgaço Contrabando|key|#141414|#58b368
Centro|Óbidos Muralha|castle|#1f4e9c|#f4d03f;Nazaré Canhão|wave|#0b5fa5|#ffffff;Peniche Ondas|shell|#118ab2|#ffd166;Aveiro Moliceiro|boat|#d62828|#ffffff;Ílhavo Bacalhau|anchor|#14304f|#ffffff;Figueira Clarabóia|lighthouse|#f4a300|#15181c;Lousã Xisto|mountain|#3d4b54|#e8e1d4;Piódão Presépio|bell|#22577a|#ffffff;Arganil Serra|stag|#386641|#f2e8cf;Belmonte Achado|ship|#7f1d1d|#f3d9a4;Monsanto Penedo|tower|#6b705c|#ffffff;Sabugal Côa|horse|#264653|#e9c46a;Almeida Estrela|star|#0b3d2e|#ffffff;Trancoso Bandarra|torch|#8d0801|#ffffff;Mêda Granito|hammers|#495057|#ffd43b;Seia Queijeira|sun|#f2b705|#15181c;Tondela Barro|cog|#a4452c|#ffffff;Pombal Pinhal|oak|#1b5e20|#ffffff;Ansião Ladeira|bridge|#5a189a|#ffffff;Mira Lagoa|wave|#00897b|#ffffff
Tejo|Tomar Janela|armillary|#a4161a|#f8edeb;Constância Rios|wave|#1565c0|#ffffff;Abrantes Tejo|bridge|#006d77|#edf6f9;Golegã Garrano|horse|#5d3a1a|#f5e0b7;Coruche Montado|corkoak|#7f4f24|#ffffff;Almeirim Panela|cog|#b5179e|#ffffff;Sintra Neblina|mountain|#2d6a4f|#ffffff;Ericeira Ouriço|shell|#023e8a|#ffffff;Mafra Carrilhão|bell|#caa21b|#15181c;Alcochete Flamingo|wing|#e05780|#ffffff;Sesimbra Espadarte|trident|#0077b6|#ffffff;Palmela Moscatel|laurel|#c98a04|#3a1a0d;Azeitão Azulejo|azulejo|#1a4f9d|#ffffff;Montijo Salinas|sun|#ef6c00|#ffffff;Alcácer Arrozal|wheat|#588157|#ffffff;Seixal Moinho|sun|#00695c|#ffca28;Barreiro Caldeira|cog|#343a40|#ff7043;Alenquer Presépio|star|#4527a0|#ffffff;Lourinhã Jurássico|mountain|#33691e|#ffeb99;Benavente Lezíria|bull|#b71c1c|#ffffff
Alentejo|Évora Planície|arch|#a61e1e|#f7d774;Elvas Aqueduto|arch|#c44900|#ffffff;Marvão Penedo|castle|#37474f|#ffffff;Estremoz Mármore|tower|#b0757d|#ffffff;Mértola Guadiana|boat|#00796b|#ffffff;Monsaraz Alqueva|wave|#1e88e5|#ffffff;Arraiolos Tapete|azulejo|#283593|#ffb74d;Beja Trigo|wheat|#e0a100|#22211c;Serpa Cante|bell|#6a040f|#ffffff;Moura Encantada|crown|#7b1fa2|#ffffff;Odemira Falésia|lighthouse|#0288d1|#ffffff;Sines Refinaria|torch|#263238|#ff9f1c;Grândola Cravo|rose|#d00000|#ffffff;Castro Verde Abetarda|eagle|#33691e|#ffffff;Vila Viçosa Tapada|stag|#1b4332|#d4af37;Portel Montado|oak|#6d4c41|#ffe0b2;Redondo Oleiro|sun|#e76f51|#ffffff;Nisa Bordado|fleur|#ad1457|#ffffff;Avis Mestre|swords|#2e7d32|#ffffff;Alvito Pousada|key|#4e342e|#ffcc80
Algarve|Sagres Promontório|compass|#0d3b66|#faf0ca;Aljezur Batata|sun|#bf5b17|#ffffff;Monchique Medronho|tree|#a4133c|#ffffff;Silves Grés|castle|#9b2226|#ffffff;Lagos Caravela|caravel|#005f99|#ffffff;Alvor Restinga|shell|#26a69a|#ffffff;Carvoeiro Algar|wave|#ffb703|#023047;Albufeira Farol|lighthouse|#f77f00|#ffffff;Loulé Entrudo|crown|#6a1b9a|#ffd54f;Alte Fonte|rose|#2196f3|#ffffff;São Brás Cortiça|corkoak|#8d6e63|#ffffff;Tavira Salinas|bridge|#ffffff|#1565c0;Olhão Cubista|azulejo|#ffffff|#0097a7;Fuseta Caíque|ship|#e63946|#ffffff;Cacela Velha Ria|boat|#0077a3|#ffffff;Castro Marim Sal|star|#90a4ae|#1a237e;Alcoutim Fronteira|swords|#455a64|#ffd180;Pico Vulcão|mountain|#212121|#e53935;Faial Marina|anchor|#1976d2|#ffffff;Porto Santo Areia|sun|#f9c74f|#1d3557"""
clubs, L, used = [], [], set(); import unicodedata; plain = lambda s: unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().upper()
SH, PT = ["heater", "iberian", "rounded", "roundel", "french", "notched", "curved", "oval"], ["plain", "halves", "base", "chevron", "plain", "bars", "stripes", "sash"]
for g, line in enumerate(T.split("\n")):
    z, rest = line.split("|", 1); L.append("Série " + z)
    for i, c in enumerate(rest.split(";")):
        n, e, a, b = c.split("|"); w = plain(n).split(" "); s = (w[0][:2] + w[-1][0])
        for t in [s, w[0][:3], w[0][0] + w[-1][:2], w[0][0] + w[0][2:4], w[0][0] + w[-1][0] + w[-1][2]] + [w[0][0] + x + y for x in "XYZWKH" for y in "ABCD"]:
            if t not in used: s = t; break
        assert s not in used and len(n) <= 24, n; used.add(s); town = " ".join(n.split(" ")[:-1])
        clubs.append(dict(slot=g * 20 + i + 1, name=n, short=s, town=town, ground=["Campo da ", "Estádio do ", "Parque do ", "Campo do "][(g * 3 + i) % 4].replace("da ", "de ").replace("do ", "de ") + town, colours=[a, b], crest=dict(shape=SH[(i * 3 + g) % 8], pattern=PT[(i * 5 + g * 3) % 8], emblem=e, top=s, year=1899 + (g * 37 + i * 13) % 80)))
assert len(clubs) == 100 and len({c["name"] for c in clubs}) == 100
pack("terras-de-portugal", dict(name="Terras de Portugal", author=ME, version="1.0", colour="#1a4f9d", cover="cover.webp", description="A hundred invented clubs from real corners of Portugal, five regional series, and a crest and a ground for each. Nazaré has its waves, Elvas its aqueduct, Olhão its white cubes. Not one of them is a real club.", leagues=L, clubs="clubs.json"), clubs=dict(clubs=clubs))
pack("on-the-radio", dict(name="On the radio", author=ME, version="1.0", colour="#7a2e1d", cover="cover.webp",
  description="Two voices on medium wave and a thermos of coffee. They see the match from the cabin at the top of the main stand and say it as it comes. With a whistle from an older kind of referee.", commentary="commentary.json", sounds=dict(goal="sounds/horn.ogg", half="sounds/whistle-2.ogg", full="sounds/whistle-3.ogg")),
  commentary=dict(mode="replace", goal=["It is in the net! {player} for {team}, and I have dropped my pencil.", "Goal at the ground! {player}! {score} here in the {minute}th minute.", "Listen to that. That noise is {player}, that noise is {team}, that noise is a goal.", "Stop the car if you are driving. {player} has scored for {team}.", "{player}! Oh, that is lovely. {team} have it, and it is {score}.", "Tell your mother, tell the neighbours: {player} has put it away for {team}."],
    owngoal=["Oh no. Oh dear, no. He has put it past his own keeper.", "Own goal. He is looking at the grass as if the grass did it."], save=["Saved by {player}! Two hands, like catching a loaf from the oven.", "{player} gets a glove to it. How, I could not tell you.", "Kept out! {player} is up and shouting at everybody.", "The keeper has it. Breathe, everyone."],
    shot=["{player} has a go...", "Here is {player}, and he hits it...", "{player}, from there...", "Room for {player}. He takes it on..."], yellow=["Into the book goes {player}. He has no complaints, or he has several.", "Yellow card, {player}. The referee writes slowly. He enjoys this part.", "That is a booking for {player} of {team}."],
    red=["Off! He is off! {team} will finish this with ten.", "Red card. A long walk, that, and a quiet one."], penalty=["Penalty! He has pointed to the spot! {team} have a penalty!", "He has given it. Penalty to {team}, and nobody near me is sitting down."], offside=["Flag up. Offside. A yard, says my colleague. Half a yard, say I.", "Offside against {team}. As you were."],
    half=["Half-time here, {score}. We have coffee, and a word from our listeners.", "There is the whistle. {home} and {away} go in at {score}."], full=["It is over! {home} and {away}, {score}. Thank you for listening.", "Full time, {score}. Mind how you go on the steps."]))
def save(name, x, sr=32000):
    d = OUT + "/on-the-radio/sounds"; os.makedirs(d, exist_ok=True); x = np.clip(x / (np.abs(x).max() + 1e-9) * .85, -1, 1); t = tempfile.mktemp(".wav"); w = wave.open(t, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t, "-af", "highpass=f=320,lowpass=f=3900,acompressor=threshold=-18dB:ratio=3", "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", d + "/" + name + ".ogg"], check=True); os.remove(t)
rng = np.random.default_rng(1978); sr = 32000
def pea(sec, last):   # a pea whistle: two close tones chopped by the ball going round, and breath
    n = int(sr * sec); t = np.arange(n) / sr; trill = .62 + .38 * np.sign(np.sin(2 * np.pi * (31 + 4 * np.sin(2 * np.pi * 3 * t)) * t)) * np.minimum(1, t * 30); f = 2310 + 60 * np.sin(2 * np.pi * 29 * t) - (60 * t / sec if last else 0); ph = 2 * np.pi * np.cumsum(f) / sr
    e = np.minimum(1, t / .012) * np.minimum(1, (sec - t) / (.09 if last else .03)); return (np.sin(ph) + .55 * np.sin(ph * 1.043 + .4) + .12 * np.sin(2 * ph) + .16 * rng.standard_normal(n)) * trill * e
gap = lambda s: np.zeros(int(sr * s))
save("whistle-2", np.concatenate([pea(.28, False), gap(.12), pea(.85, True), gap(.1)])); save("whistle-3", np.concatenate([pea(.24, False), gap(.11), pea(.24, False), gap(.11), pea(1.15, True), gap(.1)]))
def horn(f0, sec):   # the hand horn from the terrace
    n = int(sr * sec); t = np.arange(n) / sr; f = f0 * (1 - .05 * np.exp(-t * 14)) * (1 + .004 * np.sin(2 * np.pi * 5.5 * t)); ph = np.cumsum(f) / sr; x = sum(np.sin(2 * np.pi * k * ph + k) / k ** .8 for k in range(1, 14)); return np.tanh(x * .9) * np.minimum(1, t / .03) * np.minimum(1, (sec - t) / .12)
m = [horn(311, .26), gap(.05), horn(311, .22), gap(.05), horn(415, .75)]; save("horn", np.concatenate(m))
IDS = ["retro-1978", "terras-de-portugal", "night-league", "big-crests", "on-the-radio"]
def index(): json.dump({"mods": [dict(id=i, files=sorted([os.path.relpath(os.path.join(d, f), f"{OUT}/{i}").replace(os.sep, "/"), os.path.getsize(os.path.join(d, f))] for d, _, F in os.walk(f"{OUT}/{i}") for f in F)) for i in IDS]}, open(OUT + "/index.json", "w"), separators=(",", ":"))
if "covers" in sys.argv:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b = p.chromium.launch(); g = b.new_page(viewport=dict(width=720, height=960)); g.goto("file://" + R + "/tools/mods/covers.html")
        for id in IDS + ["ugandali"]:
            g.evaluate("id=>show(id)", id); g.evaluate("()=>document.fonts.ready"); g.wait_for_timeout(200); t = tempfile.mktemp(".png"); g.screenshot(path=t); im = Image.open(t).convert("RGB"); a = np.asarray(im).astype(float); r = np.random.default_rng(7); grain = r.normal(0, 5.5, a.shape[:2])[..., None]; a = np.clip(a + grain, 0, 255).astype("uint8"); to = f"{OUT}/{id}/cover.webp" if id != "ugandali" else R + "/art/mods/workshop-cover.webp"; os.makedirs(os.path.dirname(to), exist_ok=True); Image.fromarray(a).resize((600, 800), Image.LANCZOS).save(to, quality=82, method=6); os.remove(t); print(id, os.path.getsize(to))
        b.close()
index()
