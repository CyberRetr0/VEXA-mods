# VEXA Game settings, format 1

A game's **Game settings** tab in VEXA lets people do everything a mod needs without opening files: turn mods on and off, pick presets, switch between modes such as Online-safe and Full single player, and set the options mods keep in ini, cfg, json, xml or command-line files. Hotkey hints are shown too.

Each game's panel is one JSON file in this repo. Adding a game needs no VEXA code: write the file, add it to `index.json`, test it, publish.

## How VEXA uses the file

- **Current state comes from the real files.** VEXA reads every option from the game folder each time the tab opens, not from what it last wrote.
- **Saving only works while the game is closed.** VEXA refuses while any process named in `process` runs, because games rewrite their settings when they exit.
- **Touched files are backed up before every save.** Copies go to VEXA's data folder (`game-settings-backups/<game>/<time>/`); the last 10 saves are kept.
- **Only the option lines change.** The rest of each file stays as it was, line endings (CRLF or LF) included.
- **Buttons:** Save, Save & play, Recommended (fills in `recommended`) and Reset (fills in every option's `default`). Nothing is written until Save is pressed.
- **Missing files:** an option whose file (or mod file) is not in the game folder is shown greyed out with "Not installed in this game's folder" and is never written.

## index.json

Add `settings` to the game's entry. A game may have only settings, without a mods catalog: then write `"catalog": ""` (older VEXA versions need the field to be there):

```json
{ "id": "gta4", "name": "Grand Theft Auto IV", "catalog": "gta4/catalog.json", "settings": "gta4/settings.json" },
{ "id": "fh6", "name": "Forza Horizon 6", "catalog": "", "settings": "fh6/settings.json" }
```

To test before publishing: on VEXA's Mods page press "Use a folder…" and pick your local copy of this repo (or start a dev build with `VEXA_MODS=<that folder>`). The Game settings tab then reads your local settings file.

## settings.json

| Field | Meaning |
|---|---|
| `format` | `1` |
| `game` | the id used in `index.json` |
| `name` | shown in messages ("Close GTA IV first") |
| `match.files` | files that must all be in the game folder (or one folder below the library entry's install folder). The folder that holds them is the **game root**; every path below is relative to it. Same rule as `catalog.json`. |
| `process` | exe names of the running game. Saving is refused while one runs. |
| `note` | one line shown under the options |
| `hotkeys` | list of `{ "keys": "F7", "does": "ReShade effects on or off" }`, shown as a Hotkeys box |
| `groups` | boxes of options: `{ "title": "Display", "options": [ … ] }` |
| `recommended` | option id → value for the Recommended button. `"native"` for a `resolution` or `refresh` option means this PC's desktop resolution and its highest refresh rate. Leave `recommended` out to hide the button. |

Paths: forward slashes, relative to the game root, no `..`, no drive letters (same rules as `catalog.json`).

## Options

```json
{ "id": "fps", "label": "FPS counter in game", "kind": "toggle", "default": false, "help": "Shown under the switch", "binds": [ … ] }
```

| Field | Meaning |
|---|---|
| `id` | unique in this file |
| `label` | the name people see |
| `kind` | see the table below |
| `default` | the value Reset fills in, and the value shown when the file has no answer |
| `help` | optional short note next to the control |
| `choices` | `select`, `preset` and `mode`: list of `[value, "Label"]` |
| `min`, `max`, `step` | `slider` and `number` |
| `pattern` | optional regex the value must match before anything is saved (e.g. `^\\d{2,3}$`) |
| `needs` | id of a toggle or mod option: this option is greyed out while that one is off |
| `sets` | toggles: options to set when this is switched on, e.g. `{ "mode": "Borderless" }`. Modes: see below. |
| `online` | `false` marks a mod or option that is not safe online; the UI shows "Single player only" next to it |
| `binds` | where the value lives (one option can write several places) |

Kinds:

| kind | control | value |
|---|---|---|
| `mod` | switch, shown as a mod | `true` / `false` |
| `toggle` | switch | `true` / `false` |
| `select` | dropdown | the chosen value (string) |
| `preset` | dropdown, shown as a preset | the chosen value (string) |
| `slider` | slider with its number | number |
| `number` | number box | number |
| `text` | text box | string |
| `resolution` | dropdown of this PC's resolutions | `"3440x1440"` |
| `refresh` | dropdown of this PC's refresh rates for the chosen resolution | `"144"` |
| `mode` | dropdown that sets other options at once (no binds) | the chosen value, or `"custom"` |

## Binds

Every bind has `t` (its type). Without a `map`, the value is written as text: `true`/`false` become `1`/`0`, numbers lose trailing zeros (`0.35`).

**`map`** turns a value into what the file holds, per value: `{ "Fullscreen": "0", "Borderless": "1" }`. Toggles use the keys `"true"` and `"false"`. For a `move` or `rename` bind, map to `"on"` or `"off"`. When the panel reads the files, a dropdown shows the choice whose every mapped bind matches; that is how presets work.

**`write_only: true`**: written on save, ignored when reading (for values that follow from another option, like FusionFix's anti-aliasing while DLSS-IV is on).

| t | fields | does |
|---|---|---|
| `ini` | `file`, `key`, `section` (optional), `spaced` (`true` writes `Key = value`, else `key=value`) | reads and writes `key` inside `[section]`. A missing key is added at the top of its section; a missing section is added at the end. A comment after the value (`;`, `#`, or `//` after a space) is ignored when reading and kept when writing (`//` needs VEXA 1.9.88). |
| `args` | `file`, `args` (e.g. `["-width", "-height"]`), `sep` (splits the value: `"x"` turns `3440x1440` into the two args), `drop` (flags to remove, e.g. `["-windowed"]`) | command-line files like GTA IV's `commandline.txt`. Other arguments stay. The file is created if missing. |
| `json` | `file`, `key` (dot path: `"graphics.sharpen"`), `type` (`bool`, `number` or `string`; optional) | sets one value; the file is written back pretty-printed |
| `xml` | `file`, `tag`, `attr` (optional) | `attr` set: `<tag attr="value">`. Without it: `<tag>value</tag>`. The first such tag in the file. |
| `move` | `on`, `off` (file or folder paths) | a mod switch: the file sits at `on` when the mod is on, at `off` when it is off. VEXA moves it. Example: `plugins/DLSS-IV.asi` ↔ `_disabled/DLSS-IV.asi`. |
| `rename` | `path`, `suffix` (default `.off`) | a mod switch: `scripts/Mod.asi` ↔ `scripts/Mod.asi.off` |
| `copy` | `to`, `from` (value → source file, e.g. `{ "true": "_vexa/bike sounds/new.soundize", "false": "_vexa/bike sounds/stock.soundize" }`) | swaps a file that must stay at the same path in every state: the chosen value's file is copied over `to`. Reading compares `to` byte for byte with each source; the matching value is shown. Ship every source file next to the game (e.g. in a `_vexa` folder). Needs VEXA 1.9.88. |
| `launch` | same as `args` (`args`, `sep`, `drop`), no `file` | the game's own launch arguments in VEXA (Game → Settings → Arguments), for games that read options from the command line. Needs VEXA 1.9.88. |
| `launch` with `flags` | `flags` (every flag this option controls, e.g. `["-fullscreen", "-windowed", "-noborder"]`), `map` (value → the flags to add, e.g. `"Borderless": "-windowed -noborder"`) | removes every flag in `flags`, then adds the mapped ones. Without a `map` it is a switch: on adds all `flags`, off removes them. Other arguments stay. Needs VEXA 1.9.88. |
| `cvar` | `file`, `key` | Source engine cfg files (`autoexec.cfg`, `config.cfg`): reads `key "value"` or `key value` (the last line counts, as in the game), writes `key "value"`. A missing line is added at the end; a missing file is created. Needs VEXA 1.9.88. |
| `keyvalues` | `file`, `key` | KeyValues files like Source's `video.txt`: `"key"		"value"`. A missing key is added before the closing `}`. Needs VEXA 1.9.88. |

`file` may end in a `*` pattern (`"CARS/*/COCKPIT.ini"` is not allowed, but `"SCRIPTS/Cockpit/*.ini"` is): every matching file is written, and the first one is read. Use it for a setting that sits in many files.

When a move empties a folder (the `off` folder after a mod goes back on), VEXA removes the empty folders (1.9.88).

The same option can write one setting to two files (e.g. `plugins/` and `update/plugins/` copies of an ini): give it one bind per file. When reading, the first bind counts, so put the copy the game uses first.

A switch that needs several files moved (a mod with an .asi and a folder) gets one bind per file.

## Presets

A preset is a `preset` dropdown whose choices map onto binds:

```json
{ "id": "reshade", "label": "ReShade look", "kind": "preset", "default": "off",
  "choices": [["off", "Off"], ["photoreal", "Photoreal"], ["hyper", "Hyper"]],
  "binds": [
    { "t": "rename", "path": "dxgi.dll", "map": { "off": "off", "photoreal": "on", "hyper": "on" } },
    { "t": "ini", "file": "ReShade.ini", "section": "GENERAL", "key": "PresetPath", "map": { "off": "", "photoreal": ".\\reshade-presets\\Photoreal.ini", "hyper": ".\\reshade-presets\\Hyper.ini" } }
  ] }
```

## Modes

A mode sets a group of other options at once (Online-safe vs Full single player). It has no binds. `sets` gives, per choice, the option values it stands for:

```json
{ "id": "play_mode", "label": "Mode", "kind": "mode",
  "choices": [["full", "Full single player"], ["online", "Online-safe"]],
  "sets": {
    "full":   { "unlimiter": true,  "bayview_cars": true },
    "online": { "unlimiter": false, "bayview_cars": false }
  } }
```

When the panel opens, the mode shows the choice whose options all match the files, or **Custom** when none does. Picking a mode changes those options on screen; Save writes them.

Name the online choice `online`: while a game's mode is `online`, VEXA does not start its trainer (VEXA 1.9.88).

## A full example (GTA IV)

`gta4/settings.json` in this repo is the reference. It has a command-line resolution and refresh rate, a window mode written to two FusionFix keys, DLSS-IV as a mod switch that also sets FusionFix's anti-aliasing, DLSS-IV options that are greyed out while it is off, and frame generation that switches the window to Borderless.

## Checklist before publishing a game's settings

Each game's own chat tests its file, in VEXA and in the game, and then tells the VEXA chat "tested, publish it". The VEXA chat only publishes files reported tested and fixes VEXA bugs the game chats report; it does not test game files.

1. Every path exists in a real install (or is optional and shows "Not installed").
2. Test on a **copy** of the game: open the tab, check every value shown matches the files, change each option, Save, and check the files (only the right lines changed, line endings kept).
3. Turn every mod switch off and on again; the game still starts.
4. Check that Save is refused while the game runs.
5. `default` values are the mod's own defaults, so Reset gives a clean setup.
6. No personal data (user names, `C:\Users\...` paths) anywhere in the file.
