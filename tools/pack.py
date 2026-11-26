"""Build the zips of a game's bundled mods and write url/sha256/size and each file's sha256 into its catalog.

python tools/pack.py <game>            e.g. python tools/pack.py gta4
Reads   <game>/catalog.json and <game>/mods/<mod-id>/files/**
Writes  dist/<game>-<mod-id>-<version>.zip and updates <game>/catalog.json in place.
External mods are left alone (their hashes come from the author's file: see FORMAT.md).
"""
import hashlib, json, os, sys, zipfile

REPO = "CyberRetr0/VEXA-mods"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(game):
    cat_path = os.path.join(ROOT, game, "catalog.json")
    cat = json.load(open(cat_path, encoding="utf-8"))
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    for m in cat.get("mods", []):
        if m.get("source", {}).get("type") != "bundled":
            continue
        src = os.path.join(ROOT, game, "mods", m["id"], "files")
        if not os.path.isdir(src):
            sys.exit(f"{m['id']}: missing folder {src}")
        files = []
        for dp, _, fn in os.walk(src):
            for f in sorted(fn):
                full = os.path.join(dp, f)
                files.append((os.path.relpath(full, src).replace(os.sep, "/"), full))
        files.sort()
        if not files:
            sys.exit(f"{m['id']}: no files")
        name = f"{game}-{m['id']}-{m['version']}.zip"
        out = os.path.join(ROOT, "dist", name)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for rel, full in files:
                # fixed date: the same files give the same zip (and hash)
                zi = zipfile.ZipInfo("files/" + rel, (2020, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, open(full, "rb").read())
        m["files"] = [{"to": rel, "sha256": sha(full)} for rel, full in files]
        tag = f"{game}-{m['id']}-{m['version']}"
        m["source"] = {"type": "bundled", "url": f"https://github.com/{REPO}/releases/download/{tag}/{name}", "sha256": sha(out), "size": os.path.getsize(out)}
        print(f"{name}  {len(files)} files  {os.path.getsize(out)} bytes")
    json.dump(cat, open(cat_path, "w", encoding="utf-8", newline="\n"), indent=2, ensure_ascii=False)
    print("catalog updated:", cat_path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
