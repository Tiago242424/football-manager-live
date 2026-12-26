# Checks a signed Mac .app without a Mac:  python3 tools/check_mac_app.py "Matchday.app"
# Reads every program file itself (not through the signing tool) and compares: each page of code with the signature's hashes, Info.plist and the sealed list of files with theirs, every file in the app with the sealed list.
# It cannot say what macOS will ask the owner on first open; only a Mac can.
import hashlib, os, plistlib, re, struct, sys
APP = os.path.abspath(sys.argv[1]); bad = []; progs = 0; sealed = 0; ADHOC, RUNTIME, LINKER = 2, 0x10000, 0x20000
say = lambda p, t: bad.append(os.path.relpath(p, os.path.dirname(APP)) + ": " + t)
MACHO, FAT = 0xFEEDFACF, 0xCAFEBABE
def slices(b):
    if len(b) < 32: return []
    if struct.unpack("<I", b[:4])[0] == MACHO: return [b]
    if struct.unpack(">I", b[:4])[0] == FAT and struct.unpack(">I", b[4:8])[0] < 20: return [b[o:o + n] for _, _, o, n, _ in (struct.unpack(">5I", b[8 + 20 * i:28 + 20 * i]) for i in range(struct.unpack(">I", b[4:8])[0]))]
    return []
def signature(m):   # (cpu, file type, {slot: blob}) of one Mach-O
    _, cpu, _, kind, n, _, _, _ = struct.unpack("<8I", m[:32]); o = 32; sig = None
    for _ in range(n):
        c, size = struct.unpack("<2I", m[o:o + 8])
        if c == 0x1D: sig = struct.unpack("<2I", m[o + 8:o + 16])
        o += size
    if not sig: return cpu, kind, None
    s = m[sig[0]:sig[0] + sig[1]]; magic, _, cnt = struct.unpack(">3I", s[:12]); B = {}
    if magic != 0xFADE0CC0: return cpu, kind, None
    for i in range(cnt):
        t, at = struct.unpack(">2I", s[12 + 8 * i:20 + 8 * i]); B[t] = s[at:at + struct.unpack(">I", s[at + 4:at + 8])[0]]
    return cpu, kind, B
def directory(b): _, _, ver, flags, ho, io, ns, nc, lim, hs, ht, plat, pg, _ = struct.unpack(">9I4BI", b[:44]); return dict(flags=flags, ho=ho, id=b[io:b.index(b"\0", io)].decode(), ns=ns, nc=nc, lim=lim, hs=hs, ht=ht, pg=pg)
def cdhashes(p): return {hashlib.sha256(B[t]).digest()[:20] for m in slices(open(p, "rb").read()) for B in [signature(m)[2] or {}] for t in B if t == 0 or 0x1000 <= t < 0x1005}
def program(p, root=None):   # root: the bundle folder whose main program this is
    global progs
    for m in slices(open(p, "rb").read()):
        progs += 1; cpu, kind, B = signature(m)
        if cpu != 0x0100000C: say(p, "is not for Apple silicon"); continue
        if not B or 0 not in B: say(p, "has no signature"); continue
        d = directory(B[0]); H = {2: hashlib.sha256, 1: hashlib.sha1}.get(d["ht"])
        if d["ht"] != 2: say(p, "signature does not use SHA-256"); continue
        if not d["flags"] & ADHOC: say(p, "ad-hoc flag missing (flags %#x)" % d["flags"])
        if d["flags"] & RUNTIME: say(p, "hardened runtime is on: without an Apple team the frameworks would be refused")
        if d["flags"] & LINKER: say(p, "only signed by the linker")
        if 0x10000 in B and len(B[0x10000]) > 8: say(p, "has a certificate block; expected ad-hoc")
        size, code = 1 << d["pg"], B[0]
        want = lambda i: code[d["ho"] + i * d["hs"]:d["ho"] + (i + 1) * d["hs"]]
        if d["nc"] != -(-d["lim"] // size): say(p, "number of pages is wrong")
        wrong = sum(H(m[i * size:min((i + 1) * size, d["lim"])]).digest() != want(i) for i in range(d["nc"]))
        if wrong: say(p, "%d of %d code pages do not match" % (wrong, d["nc"]))
        for slot in (2, 5, 7):
            if slot <= d["ns"] and any(want(-slot)) and (slot not in B or H(B[slot]).digest() != want(-slot)): say(p, "part %d of the signature does not match" % slot)
        if root:
            for slot, f in ((1, info(root)), (3, os.path.join(root, "_CodeSignature", "CodeResources"))):
                if slot > d["ns"] or not os.path.exists(f) or H(open(f, "rb").read()).digest() != want(-slot): say(p, os.path.basename(f) + " is not sealed by the signature")
            i = plistlib.load(open(info(root), "rb")).get("CFBundleIdentifier")
            if i != d["id"]: say(p, "signed as %s but the bundle is %s" % (d["id"], i))
def info(r): return next((f for f in (r + "/Info.plist", r + "/Resources/Info.plist") if os.path.exists(f)), r + "/Info.plist")
def inner(p):   # the folder with Info.plist and _CodeSignature: Contents of an app, the current version of a framework
    if p.endswith(".app"): return p + "/Contents"
    if p.endswith(".framework"): return os.path.realpath(p + "/Versions/Current") if os.path.isdir(p + "/Versions") else p
def bundle(p):
    global sealed
    r = inner(p); I = plistlib.load(open(info(r), "rb")); main = os.path.join(r, "MacOS" if p.endswith(".app") else "", I["CFBundleExecutable"])
    if not os.path.exists(main): return say(p, "main program is missing: " + I["CFBundleExecutable"])
    program(main, r); f = r + "/_CodeSignature/CodeResources"
    if not os.path.exists(f): return say(p, "no sealed list of files")
    F = plistlib.load(open(f, "rb"))["files2"]; seen = set(); rules = plistlib.load(open(f, "rb"))["rules2"]
    left = [re.compile(k) for k, v in rules.items() if isinstance(v, dict) and v.get("omit")]
    def walk(d, rel):
        global sealed
        for e in sorted(os.listdir(d)):
            q, k = os.path.join(d, e), rel + e
            if q == main or k.startswith("_CodeSignature") or q == f: continue
            if os.path.islink(q):
                seen.add(k); t = os.readlink(q)
                if not os.path.exists(q): say(q, "link goes nowhere")
                elif not os.path.realpath(q).startswith(APP + "/"): say(q, "link leaves the app")
                if F.get(k, {}).get("symlink") != t: say(q, "link is not sealed")
                sealed += 1; continue
            if os.path.isdir(q) and e.endswith((".app", ".framework")):
                bundle(q); seen.add(k); sealed += 1
                n = inner(q); m = os.path.join(n, "MacOS" if e.endswith(".app") else "", plistlib.load(open(info(n), "rb"))["CFBundleExecutable"])
                if F.get(k, {}).get("cdhash") not in cdhashes(m): say(q, "the parent does not seal this version of it")
                continue
            if os.path.isdir(q): walk(q, k + "/"); continue
            if k == "Info.plist" or k == "PkgInfo" or any(x.search(k) for x in left): seen.add(k); continue
            seen.add(k); v = F.get(k); sealed += 1
            code = open(q, "rb").read(4) in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe")
            if code: program(q)
            if v is None: say(q, "is not in the sealed list"); continue
            v = v if isinstance(v, dict) else {"hash": v}
            if "hash2" in v:
                if hashlib.sha256(open(q, "rb").read()).digest() != v["hash2"]: say(q, "changed after signing")
            elif "cdhash" in v:
                if v["cdhash"] not in cdhashes(q): say(q, "changed after signing")
            else: say(q, "no usable hash in the sealed list")
            if code and not q.endswith(".dylib") and not os.access(q, os.X_OK): say(q, "cannot be started (permissions)")
    walk(r, "")
    for k, v in F.items():
        if k not in seen and not (isinstance(v, dict) and v.get("optional")): say(p, "sealed file is missing: " + k)
    if not os.access(main, os.X_OK): say(main, "cannot be started (permissions)")
bundle(APP); print("%s: %d program files signed ad-hoc for Apple silicon, %d sealed files checked, %d problems" % (os.path.basename(APP), progs, sealed, len(bad)))
for b in bad[:40]: print("  " + b)
sys.exit(1 if bad else 0)
