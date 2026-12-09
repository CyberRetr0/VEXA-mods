"""Check a game's catalog before it ships.

python tools/check.py <game>                         schema, ids, paths, requires/conflicts, hashes, leaks
python tools/check.py <game> --test "<game copy>"     also installs + uninstalls every mod and the full pack
                                                     on that copy with VEXA's own engine, then checks the
                                                     folder is back to how it was (never point it at an original)
"""
import hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# a VEXA dev build: set VEXA_DEV to its gamelauncher.exe (default: GameLauncher next to this repo)
VEXA_DEV = os.environ.get("VEXA_DEV", os.path.join(ROOT, "..", "GameLauncher", "src-tauri", "target", "debug", "VEXA.exe"))
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
STEP_TYPES = {"ini": {"file", "section", "key", "value"}, "delete": {"path"}, "rename": {"from", "to"}}
LEAKS = [re.compile(rb"[A-Za-z]:\\\\?Users\\\\?(?!Public)[^\\\\/\"]+", re.I), re.compile(rb"[\w.+-]+@(gmail|outlook|hotmail|yahoo)\.com", re.I)]
# the packer's own Windows user name (read here, never written in this public file)
LEAK_WORDS = [w.lower().encode() for w in {os.environ.get("USERNAME", ""), os.path.basename(os.path.expanduser("~"))} if len(w) >= 4]
errors = []


def err(msg):
    errors.append(msg)
    print("ERROR", msg)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def path_ok(p, what):
    if not isinstance(p, str) or not p or "\\" in p or p.startswith("/") or re.match(r"^[A-Za-z]:", p) or ".." in p.split("/"):
        err(f"{what}: bad path {p!r} (relative, forward slashes, no ..)")


def scan_leaks(path, binary=False):
    data = open(path, "rb").read()
    # third-party binaries carry their own authors' contacts: only the path pattern and the packer's name count there
    for rx in LEAKS[:1] if binary else LEAKS:
        m = rx.search(data)
        # a build path inside a third-party binary (its author's PDB path) is not the packer's data
        if m and binary and b".pdb" in data[m.start():m.start() + 300].lower():
            m = None
        # GitHub Actions' build machine user inside a third-party binary is not anyone's personal data
        if m and binary and m.group(0).lower().endswith(b"runneradmin"):
            m = None
        if m:
            err(f"possible personal data in {path}: {m.group(0)[:60]!r}")
    low = data.lower()
    for w in LEAK_WORDS:
        if w in low:
            err(f"possible personal data in {path}: contains {w.decode()!r}")


def check(game):
    cat_path = os.path.join(ROOT, game, "catalog.json")
    cat = json.load(open(cat_path, encoding="utf-8"))
    scan_leaks(cat_path)
    if cat.get("format") != 1: err("format must be 1")
    if cat.get("game") != game: err(f"game must be {game!r}")
    for k in ("name", "match", "versions", "mods"):
        if k not in cat: err(f"catalog misses {k}")
    for f in cat.get("match", {}).get("files", []): path_ok(f, "match.files")
    vids = set()
    for v in cat.get("versions", []):
        vids.add(v.get("id"))
        if not v.get("detect"): err(f"version {v.get('id')}: empty detect")
        for d in v.get("detect", []):
            path_ok(d.get("file"), f"version {v.get('id')} detect")
            if not ({"sha256", "file_version", "exists"} & set(d)): err(f"version {v.get('id')}: detect needs sha256, file_version or exists")
    mods = {}
    for m in cat.get("mods", []):
        i = m.get("id", "")
        if not ID.match(i): err(f"bad mod id {i!r}")
        if i in mods: err(f"duplicate mod id {i}")
        mods[i] = m
        for k in ("name", "version", "description", "author", "credit", "license", "source", "files"):
            if not m.get(k): err(f"{i}: missing {k}")
        for gv in m.get("game_versions", []):
            if gv not in vids: err(f"{i}: unknown game version {gv}")
        src = m.get("source", {})
        if src.get("type") == "bundled":
            for k in ("url", "sha256", "size"):
                if not src.get(k): err(f"{i}: source.{k} missing (run tools/pack.py {game})")
            z = os.path.join(ROOT, "dist", f"{game}-{i}-{m.get('version')}.zip")
            if os.path.exists(z) and src.get("sha256") and sha(z) != src["sha256"]: err(f"{i}: zip changed since pack (run tools/pack.py again)")
            base = os.path.join(ROOT, game, "mods", i, "files")
            for f in m.get("files", []):
                full = os.path.join(base, f.get("to", ""))
                if os.path.isfile(full):
                    if sha(full) != f.get("sha256"): err(f"{i}: {f.get('to')} changed since pack")
                    if full.lower().endswith((".ini", ".txt", ".cfg", ".xml", ".json", ".asi", ".dll", ".lua", ".dat")): scan_leaks(full, full.lower().endswith((".asi", ".dll")))
        elif src.get("type") == "external":
            for k in ("page", "file_name", "sha256"):
                if not src.get(k): err(f"{i}: external source.{k} missing")
            for f in m.get("files", []):
                if not f.get("from"): err(f"{i}: external file {f.get('to')} needs from")
        else:
            err(f"{i}: source.type must be bundled or external")
        seen = set()
        for f in m.get("files", []):
            path_ok(f.get("to"), f"{i} files")
            if not re.fullmatch(r"[0-9a-f]{64}", f.get("sha256", "")): err(f"{i}: {f.get('to')} needs sha256")
            if f.get("to", "").lower() in seen: err(f"{i}: {f.get('to')} listed twice")
            seen.add(f.get("to", "").lower())
        for s in m.get("steps", []):
            t = s.get("type")
            if t not in STEP_TYPES: err(f"{i}: unknown step {t}"); continue
            if set(s) - {"type"} != STEP_TYPES[t]: err(f"{i}: step {t} needs exactly {sorted(STEP_TYPES[t])}")
            for k in ("file", "path", "from", "to"):
                if k in s: path_ok(s[k], f"{i} step {t}")
    for i, m in mods.items():
        for r in m.get("requires", []) + m.get("conflicts", []) + m.get("overrides", []):
            if r not in mods: err(f"{i}: unknown mod {r}")
        for o in m.get("overrides", []):
            if o not in m.get("requires", []): err(f"{i}: overrides {o} but does not require it")
        for c in m.get("conflicts", []):
            if c in mods and i not in mods[c].get("conflicts", []): err(f"{i} conflicts with {c} but not the other way round")
    # the same target in two mods needs overrides
    owner = {}
    for i, m in mods.items():
        for f in m.get("files", []):
            t = f.get("to", "").lower()
            if t in owner and owner[t] not in m.get("overrides", []) and i not in mods[owner[t]].get("overrides", []):
                err(f"{t} is in {owner[t]} and {i}: one must list the other in overrides")
            owner.setdefault(t, i)
    # requires loops
    def visit(i, stack):
        if i in stack: err("requires loop: " + " -> ".join(stack + [i])); return
        for r in mods.get(i, {}).get("requires", []): visit(r, stack + [i])
    for i in mods: visit(i, [])
    for p in cat.get("packs", []):
        if not ID.match(p.get("id", "")): err(f"bad pack id {p.get('id')!r}")
        for i in p.get("mods", []):
            if i not in mods: err(f"pack {p.get('id')}: unknown mod {i}")
    return cat


def test(game, copy):
    if not os.path.isfile(VEXA_DEV):
        sys.exit(f"VEXA dev build not found at {VEXA_DEV}")
    r = subprocess.run([VEXA_DEV, "--mods-test", ROOT, game, copy], capture_output=True, text=True)
    print(r.stdout)
    if r.returncode != 0:
        err("install/uninstall test failed:\n" + r.stderr)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--test"):
        sys.exit(__doc__)
    check(sys.argv[1])
    if len(sys.argv) == 4 and not errors:
        test(sys.argv[1], sys.argv[3])
    print("OK" if not errors else f"{len(errors)} problem(s)")
    sys.exit(1 if errors else 0)
