"""Design tokens: the fp-css block (new and touched CSS) may hold literal colours and font sizes only in its first rule, the token set.
Every later rule must use var(--...) for colours and font sizes. Also checks that every token the block uses is defined. Run: python3 tests/design_tokens_test.py"""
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
ok("token set defined", len(defined) >= 30, str(len(defined)))
ok("no hard-coded colours or font sizes outside the tokens", not bad, "\n".join(bad[:20]))
ok("position chips use the tokens", ".posb.gGK { background: var(--pos-gk); }" in H)
print(f"{n} passed")
