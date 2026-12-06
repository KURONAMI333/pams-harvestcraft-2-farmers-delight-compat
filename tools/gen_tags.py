#!/usr/bin/env python3
"""Generate the c: tag bridge files for Farmer's Delight & Pam's HarvestCraft 2 Compat.

Every bridge below was derived by mechanical extraction from the real jars:

- FD side: every ``c:`` tag used as an ingredient in
  ``data/farmersdelight/recipe/**`` of FarmersDelight-1.21.1-1.3.4.jar.
- Pam's side: every ``data/c/tags/item/**`` file of the four Pam's modules and
  the ``c:`` tags their recipes read.

The script re-checks, against the jars in the Gradle cache (falling back to
``~/dev/local/cache/packjars/`` for Farmer's Delight), that every referenced
Pam's tag exists in at least one Pam's jar and every referenced item exists in
its jar, then writes the tag JSON files. Pam's references always carry
``"required": false`` so a game with only Pam's Food Core still loads.
Items from Farmer's Delight are plain strings because farmersdelight is a
required dependency of this mod.
"""

import glob
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRADLE_CACHE = os.path.expanduser("~/.gradle/caches/modules-2/files-2.1/curse.maven")
PACKJARS = os.path.expanduser("~/dev/local/cache/packjars")

# tag path under data/c/tags/item/ (without .json) -> list of values.
# "#c:..." values are Pam's tags (written with required:false);
# "pamhc2...:..." values are single Pam's items (required:false);
# "farmersdelight:..." values are Farmer's Delight items (plain).
FORWARD = {
    # Pam's raw meat/tofu-meat and ground meat into FD raw meat tags.
    # FD's own raw_beef already holds farmersdelight:minced_beef, so Pam's
    # groundbeefitem is the same kind of ingredient there.
    "foods/raw_beef": ["#c:rawbeef", "#c:groundmeats/groundbeef"],
    "foods/raw_chicken": ["#c:rawchicken", "#c:groundmeats/groundchicken"],
    "foods/raw_pork": ["#c:rawpork", "#c:groundmeats/groundpork"],
    "foods/raw_mutton": ["#c:rawmutton", "#c:groundmeats/groundmutton"],
    # A fried or boiled egg is a cooked egg for FD's bacon and eggs.
    # c:friedegg / c:boiledegg are defined only by Food Extended, but the items
    # live in Food Core, so list the items too for a Food-Core-only game.
    "foods/cooked_egg": ["#c:friedegg", "#c:boiledegg",
                         "pamhc2foodcore:friedeggitem", "pamhc2foodcore:boiledeggitem"],
    "foods/dough": ["#c:dough"],
    "foods/pasta": ["#c:pasta"],
    # c:berries is defined only by Food Extended; the berries themselves come
    # from Crops, so also list Crops' per-berry tags for Core + Crops games.
    "foods/berry": ["#c:berries",
                    "#c:crops/blackberry",
                    "#c:crops/blueberry",
                    "#c:crops/candleberry",
                    "#c:crops/cranberry",
                    "#c:crops/elderberry",
                    "#c:crops/gooseberry",
                    "#c:crops/huckleberry",
                    "#c:crops/juniperberry",
                    "#c:crops/mulberry",
                    "#c:crops/raspberry",
                    "#c:crops/strawberry",
                    ],
    "foods/vegetable": ["#c:vegetables"],
    "foods/leafy_green": ["#c:leafyvegetables"],
    # Only Pam's tofu fish item: Pam's #c:rawfish holds just vanilla cod,
    # salmon and tropical fish, so the tofu fish is the one new ingredient.
    "foods/safe_raw_fish": ["pamhc2foodextended:rawtofishitem"],
    # Bottle-style milks only. FD's c:drinks/milk is the milk bottle, so the
    # bucket (c:milk/milk) stays out; fresh milk and soy milk are substitutes.
    "drinks/milk": ["#c:milk/freshmilk", "#c:milk/soymilk"],
    "chocolate": ["#c:chocolatebar"],
}

REVERSE = {
    # FD vegetables into the vegetable tags Pam's recipes read.
    "vegetables": [
        "farmersdelight:tomato",
        "farmersdelight:onion",
        "farmersdelight:cabbage",
        "farmersdelight:cabbage_leaf",
    ],
    "vegetables/tomato": ["farmersdelight:tomato"],
    "vegetables/onion": ["farmersdelight:onion"],
    "vegetables/cabbage": ["farmersdelight:cabbage", "farmersdelight:cabbage_leaf"],
    "leafyvegetables": ["farmersdelight:cabbage", "farmersdelight:cabbage_leaf"],
    "leafyvegetables/cabbage": ["farmersdelight:cabbage", "farmersdelight:cabbage_leaf"],
    "milk": ["farmersdelight:milk_bottle"],
    "dough": ["farmersdelight:wheat_dough"],
    "groundmeats/groundbeef": ["farmersdelight:minced_beef"],
    "friedegg": ["farmersdelight:fried_egg"],
}


def find_jars():
    fd_hits = sorted(glob.glob(os.path.join(GRADLE_CACHE, "farmers-delight-398521/**/*.jar"), recursive=True))
    if not fd_hits:
        fd_hits = sorted(glob.glob(os.path.join(PACKJARS, "*FarmersDelight*.jar")))
    if not fd_hits:
        sys.exit("farmers-delight jar not found (run a build first)")
    pam_hits = sorted(glob.glob(os.path.join(GRADLE_CACHE, "pams-harvestcraft-2-*/**/*.jar"), recursive=True))
    if len(pam_hits) < 4:
        sys.exit(f"expected 4 Pam's jars in the Gradle cache, found {len(pam_hits)} (run a build first)")
    return fd_hits[0], pam_hits


def jar_index(path):
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    item_ids = set()
    for n in names:
        if "/models/item/" in n and n.endswith(".json"):
            ns = n.split("/")[1]
            item_ids.add(f"{ns}:{os.path.basename(n)[:-5]}")
    tag_ids = set()
    for n in names:
        if n.startswith("data/c/tags/item/") and n.endswith(".json"):
            tag_ids.add("c:" + n[len("data/c/tags/item/"):-5])
    return item_ids, tag_ids


def main():
    fd_jar, pam_jars = find_jars()
    fd_items, _ = jar_index(fd_jar)
    pam_items = set()
    pam_tags = set()
    for jar in pam_jars:
        items, tags = jar_index(jar)
        pam_items |= items
        pam_tags |= tags
        print(f"index {os.path.basename(jar)}: items={len(items)} c-tags={len(tags)}")
    print(f"index {os.path.basename(fd_jar)}: items={len(fd_items)}")

    errors = []
    written = []
    for table in (FORWARD, REVERSE):
        for tag_path, values in table.items():
            out_values = []
            for v in values:
                if v.startswith("#c:"):
                    if v[1:] not in pam_tags:
                        errors.append(f"{tag_path}: Pam's tag {v} does not exist in any Pam's jar")
                    out_values.append({"id": v, "required": False})
                elif v.startswith("farmersdelight:"):
                    if v not in fd_items:
                        errors.append(f"{tag_path}: FD item {v} does not exist in the FD jar")
                    out_values.append(v)
                elif v.startswith("pamhc2"):
                    if v not in pam_items:
                        errors.append(f"{tag_path}: Pam's item {v} does not exist in any Pam's jar")
                    out_values.append({"id": v, "required": False})
                else:
                    errors.append(f"{tag_path}: unsupported value kind: {v}")
            dest = os.path.join(ROOT, "src/main/resources/data/c/tags/item", tag_path + ".json")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w") as f:
                json.dump({"replace": False, "values": out_values}, f, indent=2)
                f.write("\n")
            written.append(os.path.relpath(dest, ROOT))

    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)
    print(f"wrote {len(written)} tag files:")
    for w in written:
        print(" ", w)


if __name__ == "__main__":
    main()
