# Farmer's Delight & Pam's HarvestCraft 2 Compat

Lets Farmer's Delight recipes accept Pam's HarvestCraft 2 ingredients and Pam's
recipes accept Farmer's Delight ingredients, by adding each mod's ingredients
to the shared `c:` tags the other mod's recipes read. Data-only: 23 tag files,
no blocks, items or code.

Requires Farmer's Delight and Pam's HarvestCraft 2 - Food Core on Minecraft
1.21.1 / NeoForge. Pam's Crops, Trees and Food Extended are optional: with
only Food Core installed every bridge still loads, and installing the other
modules adds their ingredients automatically.
Bugs and questions: comment on the [CurseForge page](https://www.curseforge.com/minecraft/mc-mods/farmers-delight-pams-harvestcraft-2-compat),
or DM [@kuronami333 on X](https://x.com/kuronami333).

## What it does

Farmer's Delight recipes read tags such as `c:foods/raw_beef`,
`c:foods/vegetable` and `c:drinks/milk`; Pam's HarvestCraft 2 defines its own
tag names (`c:rawbeef`, `c:vegetables`, `c:milk/freshmilk`, ...) and no
`c:foods/*` tags at all. This mod adds the Pam's tags to the Farmer's Delight
tags (Pam's ground and tofu meats into the raw meat tags, Pam's berries into
`c:foods/berry`, Pam's pasta into `c:foods/pasta`, Pam's vegetables into
`c:foods/vegetable`, and so on), and adds Farmer's Delight's tomato, onion,
cabbage, milk bottle, wheat dough, minced beef and fried egg to the tags Pam's
recipes read.

Every Pam's reference carries `"required": false`, so removing an optional
Pam's module never breaks tag loading. Full table with the items each bridge
adds: `STATUS.md`. Regenerate the tag files with `python3 tools/gen_tags.py`
(it re-checks every referenced tag and item against the real jars first).

## Build

```bash
_tools/gw . build      # from the repo root of minecraft-mod-dev: _tools/gw mod-154-fd-pams-harvestcraft-compat build
```

Output: `build/libs/fd_pams_harvestcraft_compat-0.1.0.jar`.

## License

[All Rights Reserved](LICENSE) — modpack inclusion welcome, no credit required.
Farmer's Delight is made by vectorwing and contributors; Pam's HarvestCraft 2
is made by Pam and contributors.
