# VEXA mod packages, format 1

VEXA's Mods section reads this folder layout. Each game gets one catalog. A catalog holds its mods and its "full pack" bundles. People who own the game, at a supported version, install single mods or a whole pack with one click. Uninstalling puts every file back the way it was.

Hosting:
- Public repo `CyberRetr0/VEXA-mods`, created only after the user approves.
- VEXA reads `https://raw.githubusercontent.com/CyberRetr0/VEXA-mods/main/index.json`.
- Mod zips are GitHub release assets of that repo.
- Until the repo is public, VEXA reads this local folder. On VEXA's Mods page, press "Use a folder…" and pick your local clone of this repo, or start a dev build with `VEXA_MODS=<that folder>`.

## Rules (read first)

1. **Ship the mod as people use it.** Include every file the mod adds or changes, including replaced game archives (e.g. Unlimiter's `GlobalB.lzc`). Never include untouched stock game files: a mod holds only what differs from the game.
2. **Credit every author.** `author`, `credit` and `license` are required.
3. **Bundle every mod, third-party ones too, and credit their authors in full.** VEXA is a free, easier way to get free mods: nobody is sent to another site to download.
   - `credit` names the author and where they share their work (their Discord, GitHub, site). `homepage` links there, and `notes` tells people to support the author there.
   - Keep the author's own readme and license files: ship them next to the mod's files, renamed so they don't clash (e.g. `scripts/Cockpit-README.txt`).
   - Open-source mods (MIT, GPL…) ship with their full license text. For GPL, `homepage` points to the source code.
   - If an author asks for their mod to be taken down, remove it at once.
   - `source.type = "external"` still works in VEXA (it opens a page and picks up the download) but is not used.
4. **No personal data.** No user names, no `C:\Users\...` paths, no emails, nothing in zips or JSON. `tools/check.py` scans for this.
5. **Paths:**
   - Paths are relative to the game root, with forward slashes.
   - No `..`, no drive letters, no absolute paths.
   - VEXA refuses anything else.
6. **VEXA never runs programs from a mod.** The only install steps are file copies plus the `steps` below.
7. **Test install and uninstall on a copy of the game, never on the original.** `tools/check.py --test <copy folder>` does a dry run.

## Folder layout

```
VEXA-mods/
  index.json                  list of games
  gta4/
    catalog.json              versions, mods, packs for GTA IV
    mods/<mod-id>/files/...   the mod's files, laid out like the game root (bundled mods only)
  nfsu2/
    catalog.json
    mods/<mod-id>/files/...
  tools/pack.py               builds dist/<game>-<mod>-<version>.zip and fills in sha256/size
  tools/check.py              validates catalogs, scans for leaks, dry-runs install on a copy
```

Big third-party mods (FusionFix, Cockpit, NosRefill) keep their `files/` folder out of git (see `.gitignore`): their release zip is the only public copy. To rebuild one, unpack the author's archive into `<game>/mods/<id>/files/` first.

`tools/pack.py <game>` zips each bundled mod's `files/` folder. In the zip, the files sit under `files/`. The script then writes `source.url`, `sha256` and `size` back into `catalog.json`. Run it, then `tools/check.py <game>`.

## index.json

```json
{
  "format": 1,
  "games": [
    { "id": "gta4", "name": "Grand Theft Auto IV", "catalog": "gta4/catalog.json" },
    { "id": "nfsu2", "name": "Need for Speed: Underground 2", "catalog": "nfsu2/catalog.json" }
  ]
}
```

## catalog.json

```json
{
  "format": 1,
  "game": "gta4",
  "name": "Grand Theft Auto IV",
  "match": { "files": ["GTAIV.exe"] },
  "versions": [
    {
      "id": "1.2.0.59",
      "name": "Complete Edition 1.2.0.59 (Steam)",
      "detect": [ { "file": "GTAIV.exe", "sha256": "…64 hex…" } ]
    },
    {
      "id": "1.0.8.0",
      "name": "1.0.8.0 (downgraded)",
      "detect": [ { "file": "GTAIV.exe", "file_version": "1.0.8.0" } ]
    }
  ],
  "unsupported_help": "Only the versions above are supported. To get one: …",
  "mods": [ { …mod manifest… } ],
  "packs": [
    {
      "id": "full",
      "name": "Full overhaul",
      "description": "Everything below, in the right order.",
      "mods": ["asi-loader", "fusionfix", "car-sounds"]
    }
  ]
}
```

### match

How VEXA finds the game in the user's library. A library game matches when its install folder, or one folder below it, has every file in `match.files`. The folder that holds them is the **game root**, and every mod path is relative to it.

### versions

VEXA works out the installed version from `detect`. Every entry in a version's list must match. Each entry has `file` (relative to the game root) and one of:
- `sha256`: exact file hash. Best for exe files.
- `file_version`: the Windows file version, e.g. `1.2.0.59`.
- `exists: true` / `exists: false`.

The first version whose checks all pass is the installed one. If none passes, VEXA shows "Version not supported" with `unsupported_help`, and **blocks installs**. Uninstall always works.

Careful: a mod that replaces the exe (a crack, a 4GB patch, a downgrader) changes its hash. Detect such versions by another file, or list the modded hash as its own version.

## Mod manifest (one entry of "mods")

```json
{
  "id": "fusionfix",
  "name": "FusionFix",
  "version": "3.1.0",
  "description": "Fixes and improvements for the PC version: frame pacing, shaders, widescreen.",
  "author": "ThirteenAG",
  "credit": "ThirteenAG and contributors",
  "license": "MIT",
  "homepage": "https://github.com/ThirteenAG/GTAIV.EFLC.FusionFix",
  "category": "Fixes",
  "game_versions": ["1.2.0.59"],
  "requires": ["asi-loader"],
  "conflicts": ["old-widescreen-fix"],
  "overrides": [],
  "order": 20,
  "source": {
    "type": "bundled",
    "url": "https://github.com/CyberRetr0/VEXA-mods/releases/download/gta4-fusionfix-3.1.0/gta4-fusionfix-3.1.0.zip",
    "sha256": "…",
    "size": 1234567
  },
  "files": [
    { "to": "plugins/GTAIV.EFLC.FusionFix.asi", "sha256": "…" },
    { "to": "update/common/shaders/win32_30/gta_atmoscatt_clouds.fxc", "sha256": "…" }
  ],
  "steps": [
    { "type": "ini", "file": "plugins/GTAIV.EFLC.FusionFix.ini", "section": "MAIN", "key": "FpsLimitPreset", "value": "60" },
    { "type": "delete", "path": "dinput8_old.dll" }
  ],
  "notes": "Optional text shown under the mod: known issues, tips."
}
```

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Lowercase `a-z0-9-`, unique in the catalog. Never change it after release: VEXA tracks installs by it. |
| `name`, `version`, `description` | yes | Shown in VEXA. `version` is the mod's own version, and a new one shows as an update. |
| `author`, `credit`, `license` | yes | Shown on the mod card. Use `license: "author's permission"` only with real permission. |
| `homepage` | no | "Author's page" link. |
| `category` | no | Groups mods in the list: Fixes, Graphics, Cars, Sounds, Gameplay, UI, Other. |
| `game_versions` | no | Version ids it works on. Missing means all versions in the catalog. |
| `requires` | no | Mod ids that must be installed first. VEXA installs them first, and blocks uninstalling them while this mod is in. |
| `conflicts` | no | Mod ids that cannot be in at the same time. Declare it on both sides. |
| `overrides` | no | Mod ids whose files this mod may overwrite. Must also be in `requires`. Without it, two mods writing the same file are refused. |
| `order` | no | Install order inside a pack, low first. Default 100. |
| `source` | yes | Where the files come from (below). |
| `files` | yes | Every file the mod puts in the game root, with its sha256. |
| `steps` | no | Extra changes (below), all undone on uninstall. |
| `notes` | no | Extra text. |
| `online` | no | `false`: not safe online. Shown as "Single player only" on the mod card (VEXA 1.9.88). |

### source

- **bundled**: `{ "type": "bundled", "url", "sha256", "size" }`. A zip with the files under `files/<to>`. `tools/pack.py` fills these in.
- **external**: `{ "type": "external", "page": "<author's official download page>", "file_name": "AuthorMod_v2.zip", "sha256": "<hash of that exact file>", "size": … }`. Here each `files` entry also needs `"from"`, the path inside the author's archive:
  `{ "from": "AuthorMod v2/plugins/thing.asi", "to": "plugins/thing.asi", "sha256": "…" }`.
  VEXA opens `page` and waits for the file in the user's Downloads folder, or the user picks it. VEXA checks `sha256`, then unpacks it with 7-Zip (zip, 7z or rar).

### files

`to` is the target path in the game root. `sha256` is the file as installed. VEXA uses it to verify the unpacked file and, on uninstall, to see whether the user changed the file since.

On install, for each file:
1. If the target exists and **no installed mod owns it**: back it up to `VEXA Data\Mods\<game>\backup\<mod-id>\<to>`.
2. If another installed mod owns it: refuse, unless this mod lists that mod in `overrides`. Then the other mod's file is backed up, and comes back when this mod is uninstalled.
3. Copy the new file in.

On uninstall:
- A file that existed before is restored from backup.
- A file the mod added is deleted, and folders left empty by that are removed.
- If the user changed the file since install, the changed copy is kept as `VEXA Data\Mods\<game>\changed\<to>` before restoring.

### steps (done after the files, undone in reverse)

- `{ "type": "ini", "file", "section", "key", "value" }`: set one key in an ini file under the game root. The old value (or its absence) is recorded and put back on uninstall.
- `{ "type": "delete", "path" }`: move a game-root file out of the way. It is backed up and restored on uninstall. Use it for files that break the mod, e.g. an old ASI loader.
- `{ "type": "rename", "from", "to" }`: rename a game-root file. Undone on uninstall.

Nothing else. If a mod needs something that isn't here, ask the VEXA session to add a step type. Don't work around it.

## Store page (`store`, VEXA 1.9.88)

The Mods page shows a grid of games; each opens a store page with the game's pitch, an **Install recommended** button and the tabs Overview, Mods, Trainer, Settings, Changelog and Known issues. Everything comes from an optional `store` object in `catalog.json`. Every field is optional: without one, the page falls back to the cover art and the mods' own names, categories and versions.

```json
"store": {
  "pitch": "One or two sentences on what the setup gives you.",
  "recommended": "full",
  "approved": false,
  "compat": { "online": "mixed", "coop": "Works in co-op (everyone needs the same mods)", "fps_cost": "Low (about 5%)" },
  "tested_on": "Core i5-14600K, RTX 5080, 3440x1440",
  "whats_new": { "Graphics": ["New lighting"], "Gameplay": ["Better handling"], "Fixes": ["Frame pacing"] },
  "test": { "date": "2026-12-02", "fps_avg": 144, "fps_low": 118, "resolution": "3440x1440", "settings": "Recommended", "notes": "Two hours, no crashes." },
  "media": [ { "type": "image", "url": "https://…/shot1.jpg" }, { "type": "youtube", "url": "https://youtu.be/…" } ],
  "changelog": [ { "version": "2026-12-02", "date": "2 Dec 2026", "items": ["FusionFix 3.1 added"] } ],
  "known_issues": [ "Plain text", { "text": "The menu flickers once", "fix": "Harmless, it stops after the first start." } ]
}
```

| Field | Meaning |
|---|---|
| `pitch` | Shown under the game's name. |
| `recommended` | Pack id the **Install recommended** button installs. Missing: the `full` pack, else every mod that fits the version (same as "All mods"). When it is all in, the button turns into Play. |
| `approved` | `true` shows the **Phant0m Approved** badge (grid card, store page) and the test record panel. Only set it when the user has approved the finished game. |
| `compat.online` | `"safe"` (Online-safe), `"sp"` (Single player only), `"mixed"` (has an Online-safe mode in Game settings). Missing: VEXA shows "Online-safe mode" when any mod has `online: false`. |
| `compat.coop` | `true`, `false` or a short text. |
| `compat.fps_cost` | Short text. |
| `tested_on` | The PC the setup was tested on (hardware only). |
| `whats_new` | Group → list of lines. Groups are shown as Graphics, Gameplay, World, Vehicles, Audio, Fixes, then any others. Missing: the mods, grouped by `category`. |
| `test` | The test record shown in the approval panel: `date`, `fps_avg`, `fps_low`, `resolution`, `settings`, `notes`. |
| `media` | `https` images, or `youtube` links (shown as a thumbnail that opens the video). No media until the user approves the game: the page then uses the cover art. |
| `changelog` | Newest first. Missing: the current version of every mod. |
| `known_issues` | Text, or `{ text, fix }`. |

The Trainer tab warns that trainers are single player only. When the game's Game settings has a `mode` option set to the choice `"online"`, VEXA does not start the trainer with the game and the tab says so. So name the online mode's choice `online`.

## Packs

`packs[]` lists bundles: `{ id, name, description, mods: [ids] }`.
- VEXA installs the missing ones, required mods first, then by `order`.
- External mods in a pack ask the user for their download one by one, and the rest carry on.
- Uninstalling a pack removes its mods in reverse order. Mods another installed mod still needs are skipped.
- A "full" pack should be what we tested together. Test the pack, not only the single mods.

## What VEXA stores on the user's PC

```
VEXA Data\Mods\<library game id>\state.json   installed mods: id, version, files (+ hashes), backups, step undo data
VEXA Data\Mods\<library game id>\backup\…     original files
VEXA Data\Mods\cache\…                        downloaded zips (removed after install)
```

## Checklist before handing a game's catalog to the VEXA session

1. `python tools/pack.py <game>` has run, and the catalog has url/sha256/size for every bundled mod.
2. `python tools/check.py <game>` passes: schema, ids, paths, requires/conflicts, no leaks.
3. `python tools/check.py <game> --test "<copy of the game>"` passes: it installs and uninstalls every mod and the full pack on the copy, then compares the folder with the original.
4. Every third-party mod is credited in full (author, where they share it) and ships with its own readme/license files.
5. Write `<game>/TESTED.md`: game version tested, which mods, pack tested in game (yes/no), known issues.
