"""Design tokens, whole document. Three checks:
 1. fp-css (new and touched CSS): literal colours and font sizes only in its first rule, the token set; every token it uses is defined.
 2. Migrated screens (every rule whose selector holds .mn: the round-2 menu template that every rail screen uses) hold no literal colour or font size.
 3. The rest of the document may not get worse: literals outside the allowlist (brand colours, kit/crest/badge rules, plain black and white) are held at a ratchet.
    Lower BASE_COL / BASE_FS when you migrate another screen (the test fails if you migrate and forget, and if anyone adds one).
Custom properties holding literals are token definitions and are only allowed on the theme roots (:root, .front.fm, .light).
Run: python3 tests/design_tokens_test.py"""
import re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent.parent.joinpath("index.html").read_text()
m = re.search(r'<style id="fp-css">(.*?)</style>', H, re.S)
assert m, "fp-css block missing"
css = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
rules = re.findall(r"([^{}]+)\{([^{}]*)\}", css)
tok_sel, tok_body = rules[0]
assert ":root" in tok_sel, "the first rule must be the token set"
defined = set(re.findall(r"(--[a-z0-9-]+)\s*:", tok_body))
for k in ["--fs-s", "--fs-m", "--sp-3", "--r-panel", "--glass-1", "--pos-gk", "--pos-st", "--band-1", "--band-5"]:
    assert k in defined, "missing token " + k
COL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|rgba|hsl|hsla)\(\s*[\d.]")
FS = re.compile(r"font-size\s*:\s*[\d.]+(px|rem|em|pt)|font\s*:[^;]*?\b[\d.]+(px|rem|pt)")
bad = []
for sel, body in rules[1:]:
    for decl in body.split(";"):
        d = decl.strip()
        if not d or d.startswith("--"): continue   # local custom properties may only point at tokens (checked below)
        if COL.search(d): bad.append(f"colour literal in {sel.strip()[:60]}: {d}")
        if FS.search(d): bad.append(f"font size literal in {sel.strip()[:60]}: {d}")
for sel, body in rules[1:]:
    for d in body.split(";"):
        if d.strip().startswith("--") and COL.search(d): bad.append(f"local custom property with a literal colour in {sel.strip()[:60]}: {d.strip()}")
used = set(re.findall(r"var\((--[a-z0-9-]+)", css))
known = defined | {"--acc", "--ink", "--ink2", "--ink3", "--lq", "--v", "--m", "--h", "--pc", "--bc", "--gold"}
for u in sorted(used - known): bad.append("undefined token " + u)
n = 0
def ok(name, cond, why=""):
    global n
    n += 1
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else " · " + why))
    if not cond: sys.exit(1)
# ---- whole document ----
BASE_COL, BASE_FS = 1029, 523   # ratchet: literals still outside the tokens in the older screens (migrated so far: .mn menus, LOOK roots, office rooms, scoreboard and dock, cards, tactics, classic hub)
ALLOW_HEX = {"#fff", "#ffffff", "#000", "#000000", "#1f5fbf", "#4f8cff", "#0c1a14", "#0a84ff", "#2f6fd6"}   # plain black/white and the brand blues and green
KIT_SEL = re.compile(r"\.(kit|kits|kit3d|tkit|crest|badge|shirt|jersey|scarf|logo|sponsor)\b|\[data-kit|\.fpkit|\.fplogo")   # kit, crest and sponsor art carries club colours
ROOTS = re.compile(r"^(:root|body|html|\.front\.fm|#front\.fm|\.fm|\.light|\.front\.fm\.light|#front\.fm\.light|\.front)(\s*,\s*[^{}]*)?$")
FSW = re.compile(r"font-size\s*:\s*[\d.]+(px|rem|em|pt)|font\s*:[^;]*?\b[\d.]+(px|rem|pt)")
mig, rest_col, rest_fs, ex = [], 0, 0, []
for sm in re.finditer(r"<style([^>]*)>(.*?)</style>", H, re.S):
    c2 = re.sub(r"/\*.*?\*/", "", sm.group(2), flags=re.S)
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", c2):
        sel = sel.strip(); kit = bool(KIT_SEL.search(sel))
        for decl in body.split(";"):
            d = decl.strip()
            if not d: continue
            if d.startswith("--") and ROOTS.match(sel): continue
            lits = [h.lower() for h in re.findall(r"#[0-9a-fA-F]{3,8}\b", d)]
            is_col = bool(COL.search(d)) and not (kit or (lits and all(h in ALLOW_HEX for h in lits) and not re.search(r"rgba?\(", d)))
            is_fs = bool(FSW.search(d)) and not kit
            if ".mn" in sel and (is_col or is_fs): mig.append(f"{sel[:50]}: {d[:70]}")
            elif is_col: rest_col += 1
            elif is_fs: rest_fs += 1
ok("token set defined", len(defined) >= 30, str(len(defined)))
ok("no hard-coded colours or font sizes outside the tokens", not bad, "\n".join(bad[:20]))
ok("position chips use the tokens", ".posb.gGK { background: var(--pos-gk); }" in H)
ok("migrated screens (.mn menu template) use tokens only", not mig, "\n".join(mig[:15]))
ok(f"rest of the document does not get worse: colour literals {rest_col} <= {BASE_COL}", rest_col <= BASE_COL, "lower or fix")
ok(f"rest of the document does not get worse: font-size literals {rest_fs} <= {BASE_FS}", rest_fs <= BASE_FS, "lower or fix")
ok("ratchet is tight (lower BASE_COL / BASE_FS if you migrated more)", rest_col >= BASE_COL - 5 and rest_fs >= BASE_FS - 5, f"{rest_col} vs {BASE_COL}, {rest_fs} vs {BASE_FS}")
print(f"{n} passed")