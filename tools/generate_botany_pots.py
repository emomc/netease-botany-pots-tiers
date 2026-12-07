from __future__ import annotations

import json
import shutil
import struct
import zipfile
import zlib
from contextlib import nullcontext
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(r"D:\Users\Administrator\Desktop\Botany-Pots-Tiers-main")
VANILLA_TEXTURE_ROOT = Path(r"D:\MCStudioDownload\MCX64Editor\Game\data\resource_packs\vanilla\textures\blocks")
BP = next(ROOT.glob("behavior_pack_*"))
RP = next(ROOT.glob("resource_pack_*"))

NAMESPACE = "botanypotstiers"
ENGINE = "1.21.90"
PACK_VERSION = [1, 0, 3]
BP_UUID = "f6bf0a7c-ff5a-4bb0-8f17-2f9259f04e16"
BP_MODULE_UUID = "39e6c7d0-950a-41f7-9767-7bd0a2c3cf07"
RP_UUID = "674b9ba3-d0af-4763-9b65-7a5b797f0e31"
RP_MODULE_UUID = "c4cae8ba-67cb-4f8c-bf38-4e5dc7a4f7d2"

MATERIALS = [
    "terracotta",
    "black_terracotta", "black_glazed_terracotta", "black_concrete",
    "blue_terracotta", "blue_glazed_terracotta", "blue_concrete",
    "brown_terracotta", "brown_glazed_terracotta", "brown_concrete",
    "cyan_terracotta", "cyan_glazed_terracotta", "cyan_concrete",
    "gray_terracotta", "gray_glazed_terracotta", "gray_concrete",
    "green_terracotta", "green_glazed_terracotta", "green_concrete",
    "light_blue_terracotta", "light_blue_glazed_terracotta", "light_blue_concrete",
    "light_gray_terracotta", "light_gray_glazed_terracotta", "light_gray_concrete",
    "lime_terracotta", "lime_glazed_terracotta", "lime_concrete",
    "magenta_terracotta", "magenta_glazed_terracotta", "magenta_concrete",
    "orange_terracotta", "orange_glazed_terracotta", "orange_concrete",
    "pink_terracotta", "pink_glazed_terracotta", "pink_concrete",
    "purple_terracotta", "purple_glazed_terracotta", "purple_concrete",
    "red_terracotta", "red_glazed_terracotta", "red_concrete",
    "white_terracotta", "white_glazed_terracotta", "white_concrete",
    "yellow_terracotta", "yellow_glazed_terracotta", "yellow_concrete",
    "bricks", "stone_bricks", "mossy_stone_bricks", "deepslate_bricks",
    "tuff_bricks", "mud_bricks", "prismarine_bricks", "nether_bricks",
    "red_nether_bricks", "polished_blackstone_bricks", "end_stone_bricks",
    "quartz_bricks",
]
TIERS = ["regular", "elite", "ultra", "mega"]
FORMS = ["botany_pot", "hopper_botany_pot", "waxed_botany_pot"]

TIER_SPEED = {"regular": 1, "elite": 2, "ultra": 6, "mega": 10}
TIER_OUTPUT = {"regular": 1, "elite": 2, "ultra": 3, "mega": 4}
TIER_LABEL = {"regular": "Regular", "elite": "Elite", "ultra": "Ultra", "mega": "Mega"}
COLOR_LABEL = {
    "black": "Black", "blue": "Blue", "brown": "Brown", "cyan": "Cyan",
    "gray": "Gray", "green": "Green", "light_blue": "Light Blue",
    "light_gray": "Light Gray", "lime": "Lime", "magenta": "Magenta",
    "orange": "Orange", "pink": "Pink", "purple": "Purple", "red": "Red",
    "white": "White", "yellow": "Yellow",
}

VANILLA_TEXTURES = {
    "terracotta": "hardened_clay.png",
    "bricks": "brick.png",
    "stone_bricks": "stonebrick.png",
    "mossy_stone_bricks": "stonebrick_mossy.png",
    "deepslate_bricks": "deepslate/deepslate_bricks.png",
    "tuff_bricks": "tuff_bricks.png",
    "mud_bricks": "mud_bricks.png",
    "prismarine_bricks": "prismarine_bricks.png",
    "nether_bricks": "nether_brick.png",
    "red_nether_bricks": "red_nether_brick.png",
    "polished_blackstone_bricks": "polished_blackstone_bricks.png",
    "end_stone_bricks": "end_bricks.png",
    "quartz_bricks": "quartz_bricks.png",
}
for _color in COLOR_LABEL:
    _vanilla_color = "silver" if _color == "light_gray" else _color
    VANILLA_TEXTURES[_color + "_terracotta"] = "hardened_clay_stained_" + _vanilla_color + ".png"
    VANILLA_TEXTURES[_color + "_glazed_terracotta"] = "glazed_terracotta_" + _vanilla_color + ".png"
    VANILLA_TEXTURES[_color + "_concrete"] = "concrete_" + _vanilla_color + ".png"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def remove_tree(path: Path) -> None:
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def reset_pack(pack: Path) -> None:
    for child in pack.iterdir():
        if child.name != "manifest.json":
            remove_tree(child)


def block_id(tier: str, material: str, form: str = "botany_pot") -> str:
    return f"{NAMESPACE}:{tier}_{material}_{form}"


def material_item(material: str) -> str:
    # These legacy Java-style names are not registered as Bedrock item ids in
    # the target runtime. Keep the source material names for block/texture
    # identifiers, but use the actual vanilla item id in recipes.
    aliases = {
        "terracotta": "hardened_clay",
        "bricks": "brick_block",
        "end_stone_bricks": "end_bricks",
        "nether_bricks": "nether_brick",
        "red_nether_bricks": "red_nether_brick",
        "light_gray_glazed_terracotta": "silver_glazed_terracotta",
    }
    return f"minecraft:{aliases.get(material, material)}"


def material_label(material: str) -> str:
    if material == "terracotta":
        return "Terracotta"
    if material.endswith("_glazed_terracotta"):
        return f"{COLOR_LABEL[material[:-len('_glazed_terracotta')]]} Glazed Terracotta"
    if material.endswith("_terracotta"):
        return f"{COLOR_LABEL[material[:-len('_terracotta')]]} Terracotta"
    if material.endswith("_concrete"):
        return f"{COLOR_LABEL[material[:-9]]} Concrete"
    return material.replace("_", " ").title()


def pot_name(tier: str, material: str, form: str) -> str:
    label = f"{TIER_LABEL[tier]} {material_label(material)}"
    if form == "hopper_botany_pot":
        label += " Hopper Pot"
    elif form == "waxed_botany_pot":
        label += " Waxed Pot"
    else:
        label += " Pot"
    return label


def manifest() -> None:
    bp_manifest = {
        "format_version": 2,
        "header": {
            "description": "Standalone Botany Pots Tiers behavior pack for NetEase Bedrock",
            "name": "Botany Pots Tiers - Behavior",
            "uuid": BP_UUID,
            "version": PACK_VERSION,
            "min_engine_version": [1, 21, 90],
        },
        "modules": [{"type": "data", "uuid": BP_MODULE_UUID, "version": PACK_VERSION}],
        "dependencies": [{"uuid": RP_UUID, "version": PACK_VERSION}],
    }
    rp_manifest = {
        "format_version": 2,
        "header": {
            "description": "Standalone Botany Pots Tiers resource pack for NetEase Bedrock",
            "name": "Botany Pots Tiers - Resources",
            "uuid": RP_UUID,
            "version": PACK_VERSION,
            "min_engine_version": [1, 21, 90],
        },
        "modules": [{"type": "resources", "uuid": RP_MODULE_UUID, "version": PACK_VERSION}],
    }
    write_json(BP / "manifest.json", bp_manifest)
    write_json(RP / "manifest.json", rp_manifest)


def geometry() -> None:
    def cube(origin, size, material):
        uv = {}
        for face in ("down", "up", "north", "south", "west", "east"):
            uv[face] = {
                "uv": [0, 0],
                "uv_size": [size[0], size[1]],
                "material_instance": material,
            }
        return {"origin": origin, "size": size, "uv": uv}

    pot = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.botanypotstiers.pot",
                "texture_width": 16,
                "texture_height": 16,
                "visible_bounds_width": 1.2,
                "visible_bounds_height": 1.0,
                "visible_bounds_offset": [0, 0.5, 0],
            },
            "bones": [
                {"name": "pot", "pivot": [0, 8, 0], "cubes": [
                    cube([-6, 0, -6], [12, 8, 12], "material"),
                    cube([-7, 4, -7], [14, 2, 14], "stripe"),
                    cube([-5, 8, -5], [10, 2, 10], "material_top"),
                ]},
            ],
        }],
    }
    hopper = json.loads(json.dumps(pot))
    hopper["minecraft:geometry"][0]["description"]["identifier"] = "geometry.botanypotstiers.hopper_pot"
    hopper["minecraft:geometry"][0]["bones"][0]["cubes"].append(cube([-7, -1, -7], [14, 5, 14], "hopper_outside"))
    write_json(RP / "models" / "blocks" / "botany_pot.geo.json", pot)
    write_json(RP / "models" / "blocks" / "hopper_pot.geo.json", hopper)


def write_neutral_stripe(path: Path) -> None:
    """Create the regular-tier neutral stripe without requiring image libraries."""
    width = height = 16
    pixels = bytearray()
    for y in range(height):
        pixels.append(0)
        for x in range(width):
            border = x < 3 or x >= 13 or y < 3 or y >= 13
            if border:
                pixels.extend((112, 118, 126, 255))
            else:
                pixels.extend((0, 0, 0, 0))

    def chunk(kind: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)

    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)))
    png.extend(chunk(b"IDAT", zlib.compress(bytes(pixels), 9)))
    png.extend(chunk(b"IEND", b""))
    path.write_bytes(bytes(png))


def texture_registry() -> None:
    (RP / "textures" / "blocks").mkdir(parents=True, exist_ok=True)
    (RP / "textures" / "items").mkdir(parents=True, exist_ok=True)
    texture_data = {}
    for material in MATERIALS:
        texture_data[f"bpt_{material}"] = {"textures": f"textures/blocks/{material}"}
    texture_data.update({
        "bpt_regular": {"textures": "textures/blocks/regular"},
        "bpt_elite": {"textures": "textures/blocks/elite"},
        "bpt_ultra": {"textures": "textures/blocks/ultra"},
        "bpt_mega": {"textures": "textures/blocks/mega"},
        "bpt_hopper_outside": {"textures": "textures/blocks/hopper_outside"},
        "bpt_hopper_inside": {"textures": "textures/blocks/hopper_inside"},
        "bpt_hopper_top": {"textures": "textures/blocks/hopper_top"},
    })
    write_json(RP / "textures" / "terrain_texture.json", {
        "resource_pack_name": "Botany Pots Tiers",
        "texture_name": "atlas.terrain",
        "texture_data": texture_data,
    })
    item_data = {
        "bpt_elite_upgrade": {"textures": "textures/items/elite_upgrade"},
        "bpt_ultra_upgrade": {"textures": "textures/items/ultra_upgrade"},
        "bpt_mega_upgrade": {"textures": "textures/items/mega_upgrade"},
    }
    write_json(RP / "textures" / "item_texture.json", {
        "resource_pack_name": "Botany Pots Tiers",
        "texture_name": "atlas.items",
        "texture_data": item_data,
    })
    blocks = {"format_version": ENGINE}
    for tier in TIERS:
        for material in MATERIALS:
            for form in FORMS:
                blocks[block_id(tier, material, form)] = {
                    "sound": "stone",
                    "textures": f"bpt_{material}",
                    "carried_textures": f"bpt_{material}",
                }
    write_json(RP / "blocks.json", blocks)
    source_block = SOURCE / "common" / "src" / "main" / "resources" / "assets" / NAMESPACE / "textures" / "block"
    source_item = SOURCE / "common" / "src" / "main" / "resources" / "assets" / NAMESPACE / "textures" / "item"
    previous_resources = ROOT / "dist" / "BotanyPotsTiers_Resources.mcpack"
    with zipfile.ZipFile(previous_resources) if not SOURCE.exists() else nullcontext() as archive:
        for name in ("elite.png", "ultra.png", "mega.png"):
            target = RP / "textures" / "blocks" / name
            if archive is None:
                shutil.copyfile(source_block / name, target)
            else:
                target.write_bytes(archive.read("textures/blocks/" + name))
        for name in ("elite_upgrade.png", "ultra_upgrade.png", "mega_upgrade.png"):
            target = RP / "textures" / "items" / name
            if archive is None:
                shutil.copyfile(source_item / name, target)
            else:
                target.write_bytes(archive.read("textures/items/" + name))
    write_neutral_stripe(RP / "textures" / "blocks" / "regular.png")
    for material, relative in VANILLA_TEXTURES.items():
        vanilla = VANILLA_TEXTURE_ROOT / relative
        target = RP / "textures" / "blocks" / (material + ".png")
        if not vanilla.exists():
            raise FileNotFoundError("Missing vanilla texture: {}".format(vanilla))
        shutil.copyfile(vanilla, target)
    for name in ("hopper_outside.png", "hopper_inside.png", "hopper_top.png"):
        # These are vanilla references in terrain_texture.json; local copies keep the pack self-contained.
        vanilla = VANILLA_TEXTURE_ROOT / name
        if not vanilla.exists():
            raise FileNotFoundError("Missing vanilla hopper texture: {}".format(vanilla))
        shutil.copyfile(vanilla, RP / "textures" / "blocks" / name)


def block_json(tier: str, material: str, form: str) -> dict:
    hopper = form == "hopper_botany_pot"
    screen = "botanypotstiers.hopper_pot_screen" if hopper else "botanypotstiers.basic_pot_screen"
    size = 15 if hopper else 2
    hopper_config = {
        "input": True,
        "input_slot": [{"face": 1, "slot": [0, 1]}],
        "output": True,
    } if hopper else {"input": False, "output": False}
    texture = f"bpt_{material}"
    stripe = f"bpt_{tier}"
    geometry_id = "geometry.botanypotstiers.hopper_pot" if hopper else "geometry.botanypotstiers.pot"
    return {
        "format_version": ENGINE,
        "minecraft:block": {
            "description": {
                "identifier": block_id(tier, material, form),
                "category": "botany_pots",
                # Creative groups are registered through netease_group/group_config.json.
                # Modern block schemas require menu_category.group to be a namespaced
                # identifier; leaving the localization key here makes block registry
                # loading fail before recipes are parsed.
                "menu_category": {"category": "construction"},
            },
            "components": {
                "minecraft:display_name": f"tile.{NAMESPACE}:{tier}_{material}_{form}.name",
                "minecraft:geometry": {"identifier": geometry_id},
                "minecraft:material_instances": {
                    "*": {"texture": texture, "render_method": "alpha_test", "ambient_occlusion": True},
                    "material": {"texture": texture, "render_method": "alpha_test"},
                    "material_top": {"texture": texture, "render_method": "alpha_test"},
                    "stripe": {"texture": stripe, "render_method": "alpha_test"},
                    # All instances in one material_instances object must use
                    # the same transparency mode on NetEase Bedrock. The
                    # tier stripe contains transparent pixels, so alpha_test
                    # is the compatible mode for every hopper face as well.
                    "hopper_outside": {"texture": "bpt_hopper_outside", "render_method": "alpha_test"},
                    "hopper_inside": {"texture": "bpt_hopper_inside", "render_method": "alpha_test"},
                    "hopper_top": {"texture": "bpt_hopper_top", "render_method": "alpha_test"},
                },
                "minecraft:item_visual": {
                    "geometry": {"identifier": geometry_id},
                    "material_instances": {
                        "*": {"texture": texture, "render_method": "alpha_test"},
                        "material": {"texture": texture, "render_method": "alpha_test"},
                        "material_top": {"texture": texture, "render_method": "alpha_test"},
                        "stripe": {"texture": stripe, "render_method": "alpha_test"},
                        "hopper_outside": {"texture": "bpt_hopper_outside", "render_method": "alpha_test"},
                        "hopper_inside": {"texture": "bpt_hopper_inside", "render_method": "alpha_test"},
                        "hopper_top": {"texture": "bpt_hopper_top", "render_method": "alpha_test"},
                    },
                },
                "minecraft:selection_box": {"origin": [-8, 0, -8], "size": [16, 16, 16]},
                "minecraft:collision_box": {"origin": [-8, 0, -8], "size": [16, 16, 16]},
                "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.8},
                "minecraft:destructible_by_explosion": {"explosion_resistance": 2.0},
                "minecraft:light_dampening": 0,
                "minecraft:loot": f"loot_tables/blocks/{tier}_{material}_{form}.json",
                "netease:solid": {"value": True},
                "netease:block_entity": {"tick": True, "movable": False},
                "netease:block_container": {
                    "custom_description": f"block.{NAMESPACE}.{tier}_{material}_{form}",
                    "screen_name": screen,
                    "container_size": size,
                    "hopper": hopper_config,
                },
            },
        },
    }


def loot_json(identifier: str) -> dict:
    return {"pools": [{"rolls": 1, "entries": [{"type": "item", "name": identifier, "weight": 1}]}]}


def blocks_and_loot() -> None:
    for tier in TIERS:
        for material in MATERIALS:
            for form in FORMS:
                identifier = block_id(tier, material, form)
                write_json(BP / "blocks" / f"{tier}_{material}_{form}.json", block_json(tier, material, form))
                write_json(BP / "loot_tables" / "blocks" / f"{tier}_{material}_{form}.json", loot_json(identifier))


def item_json(item_name: str, label: str) -> dict:
    return {
        "format_version": ENGINE,
        "minecraft:item": {
            "description": {
                "identifier": f"{NAMESPACE}:{item_name}",
                "menu_category": {"category": "items"},
            },
            "components": {
                # 1.21.90 item schema uses the texture map form here.
                "minecraft:icon": {"textures": {"default": f"bpt_{item_name}"}},
                "minecraft:display_name": {"value": f"item.{NAMESPACE}.{item_name}"},
                "minecraft:max_stack_size": 64,
            },
        },
    }


def items_and_tags() -> None:
    for item, label in (
        ("elite_upgrade", "Elite Upgrade"),
        ("ultra_upgrade", "Ultra Upgrade"),
        ("mega_upgrade", "Mega Upgrade"),
    ):
        write_json(BP / "items" / f"{item}.json", item_json(item, label))
    for tier in TIERS:
        ids = [block_id(tier, material, "botany_pot") for material in MATERIALS]
        hopper_ids = [block_id(tier, material, "hopper_botany_pot") for material in MATERIALS]
        write_json(BP / "tags" / "items" / f"{tier}_botany_pots.json", {"replace": False, "values": ids})
        write_json(BP / "tags" / "items" / f"{tier}_hopper_botany_pots.json", {"replace": False, "values": hopper_ids})


def unlock() -> dict:
    # The 1.21.90 recipe loader accepts the AlwaysUnlocked record directly.
    # The list form is parsed by some Bedrock builds but rejected by the
    # NetEase recipe validator for upgrade recipes.
    return {"context": "AlwaysUnlocked"}


def shaped(identifier: str, pattern: list[str], key: dict, result: str, group: str) -> dict:
    return {
        "format_version": "1.20.0",
        "minecraft:recipe_shaped": {
            "description": {"identifier": identifier},
            "tags": ["crafting_table"],
            "unlock": unlock(),
            "group": group,
            "pattern": pattern,
            "key": key,
            "result": {"item": result, "count": 1},
        },
    }


def shapeless(identifier: str, ingredients: list[dict], result: str, group: str) -> dict:
    return {
        "format_version": "1.20.0",
        "minecraft:recipe_shapeless": {
            "description": {"identifier": identifier},
            "tags": ["crafting_table"],
            "unlock": unlock(),
            "group": group,
            "ingredients": ingredients,
            "result": {"item": result, "count": 1},
        },
    }


def recipes() -> None:
    for material in MATERIALS:
        regular = block_id("regular", material, "botany_pot")
        regular_hopper = block_id("regular", material, "hopper_botany_pot")
        regular_waxed = block_id("regular", material, "waxed_botany_pot")
        shaped(
            f"{NAMESPACE}:regular_{material}_botany_pot",
            ["MMM", "MFM", "MMM"],
            {"M": {"item": material_item(material)}, "F": {"item": "minecraft:flower_pot"}},
            regular, "botanypotstiers:regular_basic_pot",
        )
        write_json(BP / "recipes" / f"regular_{material}_botany_pot.json", shaped(
            f"{NAMESPACE}:regular_{material}_botany_pot",
            ["MMM", "MFM", "MMM"],
            {"M": {"item": material_item(material)}, "F": {"item": "minecraft:flower_pot"}},
            regular, "botanypotstiers:regular_basic_pot",
        ))
        write_json(BP / "recipes" / f"regular_{material}_hopper_botany_pot.json", shapeless(
            f"{NAMESPACE}:regular_{material}_hopper_botany_pot",
            [{"item": "minecraft:hopper"}, {"item": regular}], regular_hopper,
            "botanypotstiers:regular_hopper_pot",
        ))
        write_json(BP / "recipes" / f"regular_{material}_waxed_botany_pot.json", shapeless(
            f"{NAMESPACE}:regular_{material}_waxed_botany_pot",
            [{"item": "minecraft:honeycomb"}, {"item": regular}], regular_waxed,
            "botanypotstiers:regular_waxed_pot",
        ))

        for tier in ("elite", "ultra", "mega"):
            previous = TIERS[TIERS.index(tier) - 1]
            block_item = {"item": {"elite": "minecraft:iron_block", "ultra": "minecraft:diamond_block", "mega": "minecraft:netherite_block"}[tier]}
            catalyst = {"elite": "minecraft:ender_pearl", "ultra": "minecraft:nether_star", "mega": "minecraft:enchanted_golden_apple"}[tier]
            target = block_id(tier, material, "botany_pot")
            target_hopper = block_id(tier, material, "hopper_botany_pot")
            target_waxed = block_id(tier, material, "waxed_botany_pot")
            # NetEase 1.21.90 does not resolve custom tags/items in recipe
            # ingredients. Use an explicit same-material input for every
            # generated recipe; the dedicated *_same_material recipes remain
            # as backwards-compatible aliases with distinct identifiers.
            key_generic = {"M": {"item": material_item(material)}, "A": {"item": catalyst}, "P": {"item": block_id(previous, material, "botany_pot")}, "B": block_item}
            key_same = {"A": {"item": catalyst}, "P": {"item": block_id(previous, material, "botany_pot")}, "B": block_item}
            write_json(BP / "recipes" / f"{tier}_{material}_botany_pot.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_botany_pot", ["MAM", "MPM", "BMB"], key_generic, target, f"botanypotstiers:{tier}_basic_pot"
            ))
            write_json(BP / "recipes" / f"{tier}_{material}_botany_pot_same_material.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_botany_pot_same_material", [" A ", " P ", "B B"], key_same, target, f"botanypotstiers:{tier}_basic_pot"
            ))
            hopper_key_generic = dict(key_generic)
            write_json(BP / "recipes" / f"{tier}_{material}_hopper_botany_pot_upgrade.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_hopper_botany_pot_upgrade", ["MAM", "MPM", "BMB"], {**hopper_key_generic, "P": {"item": block_id(previous, material, "hopper_botany_pot")}}, target_hopper, f"botanypotstiers:{tier}_hopper_pot"
            ))
            write_json(BP / "recipes" / f"{tier}_{material}_hopper_botany_pot_upgrade_same_material.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_hopper_botany_pot_upgrade_same_material", [" A ", " P ", "B B"], {**key_same, "P": {"item": block_id(previous, material, "hopper_botany_pot")}}, target_hopper, f"botanypotstiers:{tier}_hopper_pot"
            ))
            quick_key = {**key_generic, "H": {"item": "minecraft:hopper"}}
            write_json(BP / "recipes" / f"{tier}_{material}_hopper_botany_pot_upgrade_quick.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_hopper_botany_pot_upgrade_quick", ["HMA", "MPM", "BMB"], {**quick_key, "P": {"item": block_id(previous, material, "botany_pot")}}, target_hopper, f"botanypotstiers:quick_{tier}_hopper_pot"
            ))
            write_json(BP / "recipes" / f"{tier}_{material}_hopper_botany_pot_upgrade_quick_same_material.json", shaped(
                f"{NAMESPACE}:{tier}_{material}_hopper_botany_pot_upgrade_quick_same_material", ["H A", " P ", "B B"], {**key_same, "H": {"item": "minecraft:hopper"}, "P": {"item": block_id(previous, material, "botany_pot")}}, target_hopper, f"botanypotstiers:quick_{tier}_hopper_pot"
            ))
            write_json(BP / "recipes" / f"{tier}_{material}_hopper_botany_pot.json", shapeless(
                f"{NAMESPACE}:{tier}_{material}_hopper_botany_pot", [{"item": "minecraft:hopper"}, {"item": target}], target_hopper, f"botanypotstiers:{tier}_hopper_pot"
            ))
            write_json(BP / "recipes" / f"{tier}_{material}_waxed_botany_pot.json", shapeless(
                f"{NAMESPACE}:{tier}_{material}_waxed_botany_pot", [{"item": "minecraft:honeycomb"}, {"item": target}], target_waxed, f"botanypotstiers:waxed_{tier}_pot"
            ))

    upgrade_recipes = {
        "elite": ("minecraft:iron_block", "minecraft:ender_pearl"),
        "ultra": ("minecraft:diamond_block", "minecraft:nether_star"),
        "mega": ("minecraft:netherite_block", "minecraft:enchanted_golden_apple"),
    }
    for tier, (block, catalyst) in upgrade_recipes.items():
        write_json(BP / "recipes" / f"{tier}_upgrade.json", shaped(
            f"{NAMESPACE}:{tier}_upgrade", ["BBA"], {"B": {"item": block}, "A": {"item": catalyst}}, f"{NAMESPACE}:{tier}_upgrade", f"botanypotstiers:{tier}_upgrade"
        ))


def language() -> None:
    lines_en = ["## Botany Pots Tiers"]
    lines_zh = ["## Botany Pots Tiers"]
    for tier in TIERS:
        for material in MATERIALS:
            for form in FORMS:
                key = f"tile.{NAMESPACE}:{tier}_{material}_{form}.name"
                name = pot_name(tier, material, form)
                lines_en.append(f"{key}={name}")
                zh_tier = {"regular": "普通", "elite": "精英", "ultra": "超凡", "mega": "终极"}[tier]
                lines_zh.append(f"{key}={zh_tier}{material_label(material)}{('漏斗' if form == 'hopper_botany_pot' else '涂蜡' if form == 'waxed_botany_pot' else '')}植物盆")
    for item, label, zh in (("elite_upgrade", "Elite Upgrade", "精英升级件"), ("ultra_upgrade", "Ultra Upgrade", "超凡升级件"), ("mega_upgrade", "Mega Upgrade", "终极升级件")):
        lines_en.append(f"item.{NAMESPACE}:{item}.name={label}")
        lines_zh.append(f"item.{NAMESPACE}:{item}.name={zh}")
    write_text(RP / "texts" / "en_US.lang", "\n".join(lines_en) + "\n")
    write_text(RP / "texts" / "zh_CN.lang", "\n".join(lines_zh) + "\n")
    write_text(RP / "texts" / "languages.json", "[\"en_US\", \"zh_CN\"]\n")


def ui() -> None:
    # The native container templates provide inventory transfer and slot persistence.
    value = {
        "namespace": "botanypotstiers",
        "basic_grid": {
            "type": "grid", "size": [72, 18], "grid_dimensions": [2, 1],
            "grid_item_template": "netease_container.custom_grid_item",
            "collection_name": "netease_container", "maximum_grid_items": 2,
        },
        "hopper_grid": {
            "type": "grid", "size": [90, 54], "grid_dimensions": [5, 3],
            "grid_item_template": "netease_container.custom_grid_item",
            "collection_name": "netease_container", "maximum_grid_items": 15,
        },
        "basic_panel": {
            "type": "panel", "size": [176, 166], "controls": [
                {"title@common.container_label": {"text": "#container_title", "offset": [8, 6]}},
                {"basic_grid@botanypotstiers.basic_grid": {"offset": [52, 28]}},
                {"inventory_panel@common.inventory_panel_bottom_half_with_label": {"offset": [0, 72]}},
                {"hotbar@common.hotbar_grid_template": {"offset": [0, 130]}},
            ],
        },
        "hopper_panel": {
            "type": "panel", "size": [176, 184], "controls": [
                {"title@common.container_label": {"text": "#container_title", "offset": [8, 6]}},
                {"hopper_grid@botanypotstiers.hopper_grid": {"offset": [43, 20]}},
                {"inventory_panel@common.inventory_panel_bottom_half_with_label": {"offset": [0, 90]}},
                {"hotbar@common.hotbar_grid_template": {"offset": [0, 148]}},
            ],
        },
        "basic_pot_screen@common.inventory_screen_common": {
            "$screen_content": "botanypotstiers.basic_panel",
            "$screen_bg_content": "common.screen_background",
        },
        "hopper_pot_screen@common.inventory_screen_common": {
            "$screen_content": "botanypotstiers.hopper_panel",
            "$screen_bg_content": "common.screen_background",
        },
    }
    write_json(RP / "ui" / "botany_pots.json", value)


def creative_groups() -> None:
    groups = []
    for tier in TIERS:
        ids = [block_id(tier, material, form) for material in MATERIALS for form in FORMS]
        groups.append({
            "group_name": f"itemGroup.name.botany_pots.{tier}",
            "icon": ids[0],
            "list": ids,
        })
    write_json(BP / "netease_group" / "group_config.json", {"groups": groups})
    write_json(BP / "netease_tab" / "category_config.json", {
        "category": [{
            "name": "botany_pots",
            "labelText": "itemCategory.name.botany_pots",
            "icon": f"textures/blocks/{MATERIALS[0]}",
            "sort_by_identifier": False,
        }]
    })
    write_text(RP / "texts" / "en_US.lang", (RP / "texts" / "en_US.lang").read_text(encoding="utf-8") + "itemCategory.name.botany_pots=Botany Pots\nitemGroup.name.botany_pots=Botany Pots\n" + "\n".join(f"itemGroup.name.botany_pots.{tier}={TIER_LABEL[tier]}" for tier in TIERS) + "\n")
    write_text(RP / "texts" / "zh_CN.lang", (RP / "texts" / "zh_CN.lang").read_text(encoding="utf-8") + "itemCategory.name.botany_pots=植物盆栽\nitemGroup.name.botany_pots=植物盆栽\n" + "\n".join(f"itemGroup.name.botany_pots.{tier}={label}" for tier, label in (("regular", "普通"), ("elite", "精英"), ("ultra", "超凡"), ("mega", "终极"))) + "\n")


def scripts() -> None:
    package = BP / "botanyPotsTiersScripts"
    package.mkdir(parents=True, exist_ok=True)
    write_text(package / "__init__.py", "")
    write_text(package / "modMain.py", '''# -*- coding: utf-8 -*-
from mod.common.mod import Mod
import mod.server.extraServerApi as serverApi


@Mod.Binding(name="BotanyPotsTiers", version="1.0.3")
class BotanyPotsTiersMod(object):
    @Mod.InitServer()
    def init_server(self):
        serverApi.RegisterSystem(
            "BotanyPotsTiers",
            "BotanyPotsTiersServer",
            "botanyPotsTiersScripts.server.BotanyPotsTiersServerSystem"
        )

    @Mod.DestroyServer()
    def destroy_server(self):
        pass
''')
    # Keep the hand-audited runtime implementation in a standalone template so
    # regeneration cannot silently restore the old event-field assumptions.
    template = ROOT / "tools" / "server_template.py"
    if template.exists():
        shutil.copyfile(template, package / "server.py")
        return
    write_text(package / "__init__.py", "")
    write_text(package / "modMain.py", '''# -*- coding: utf-8 -*-\nfrom mod.common.mod import Mod\nimport mod.server.extraServerApi as serverApi\n\n\n@Mod.Binding(name="BotanyPotsTiers", version="1.0.0")\nclass BotanyPotsTiersMod(object):\n    @Mod.InitServer()\n    def init_server(self):\n        serverApi.RegisterSystem(\n            "BotanyPotsTiers",\n            "BotanyPotsTiersServer",\n            "botanyPotsTiersScripts.server.BotanyPotsTiersServerSystem"\n        )\n\n    @Mod.DestroyServer()\n    def destroy_server(self):\n        pass\n''')
    write_text(package / "server.py", '''# -*- coding: utf-8 -*-\nfrom __future__ import division\n\nimport copy\n\nfrom mod.server.system.serverSystem import ServerSystem\nimport mod.server.extraServerApi as serverApi\n\n\nNS = "botanypotstiers"\nTIERS = {"regular": (1, 1), "elite": (2, 2), "ultra": (6, 3), "mega": (10, 4)}\nFORMS = ("botany_pot", "hopper_botany_pot", "waxed_botany_pot")\nBASE_TICKS = 30 * 20\n\n# Vanilla crop table. Each entry accepts dirt plus the listed canonical substrate.\nCROPS = {\n    "minecraft:wheat_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:wheat", 1), ("minecraft:wheat_seeds", 1))},\n    "minecraft:carrot": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:carrot", 1),)},\n    "minecraft:potato": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:potato", 1),)},\n    "minecraft:beetroot_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:beetroot", 1), ("minecraft:beetroot_seeds", 1))},\n    "minecraft:pumpkin_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:pumpkin", 1), ("minecraft:pumpkin_seeds", 1))},\n    "minecraft:melon_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:melon", 3), ("minecraft:melon_seeds", 1))},\n    "minecraft:torchflower_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:torchflower", 1), ("minecraft:torchflower_seeds", 1))},\n    "minecraft:pitcher_pod": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:pitcher_plant", 1), ("minecraft:pitcher_pod", 1))},\n    "minecraft:nether_wart": {"soil": ("minecraft:soul_sand",), "drops": (("minecraft:nether_wart", 2),)},\n    "minecraft:cocoa_beans": {"soil": ("minecraft:jungle_log", "minecraft:dirt"), "drops": (("minecraft:cocoa_beans", 3),)},\n    "minecraft:sugar_cane": {"soil": ("minecraft:dirt", "minecraft:sand", "minecraft:grass_block"), "drops": (("minecraft:sugar_cane", 1),)},\n    "minecraft:cactus": {"soil": ("minecraft:sand", "minecraft:red_sand"), "drops": (("minecraft:cactus", 1),)},\n    "minecraft:bamboo": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:sand"), "drops": (("minecraft:bamboo", 1),)},\n    "minecraft:kelp": {"soil": ("minecraft:sand", "minecraft:gravel", "minecraft:dirt"), "drops": (("minecraft:kelp", 1),)},\n    "minecraft:seagrass": {"soil": ("minecraft:sand", "minecraft:gravel", "minecraft:dirt"), "drops": (("minecraft:seagrass", 1),)},\n    "minecraft:sweet_berries": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:sweet_berries", 2),)},\n    "minecraft:glow_berries": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:glow_berries", 2),)},\n    "minecraft:chorus_flower": {"soil": ("minecraft:end_stone",), "drops": (("minecraft:chorus_fruit", 1), ("minecraft:chorus_flower", 1))},\n    "minecraft:red_mushroom": {"soil": ("minecraft:dirt", "minecraft:mycelium", "minecraft:podzol"), "drops": (("minecraft:red_mushroom", 1),)},\n    "minecraft:brown_mushroom": {"soil": ("minecraft:dirt", "minecraft:mycelium", "minecraft:podzol"), "drops": (("minecraft:brown_mushroom", 1),)},\n    "minecraft:vine": {"soil": ("minecraft:dirt", "minecraft:stone"), "drops": (("minecraft:vine", 1),)},\n}\n\n\nclass BotanyPotsTiersServerSystem(ServerSystem):\n    def __init__(self, namespace, system_name):\n        ServerSystem.__init__(self, namespace, system_name)\n        self.level_id = serverApi.GetLevelId()\n        engine_ns = serverApi.GetEngineNamespace()\n        engine_sys = serverApi.GetEngineSystemName()\n        self.ListenForEvent(engine_ns, engine_sys, "ServerBlockEntityTickEvent", self, self.on_block_entity_tick)\n        self.ListenForEvent(engine_ns, engine_sys, "ServerPlaceBlockEntityEvent", self, self.on_place_block_entity)\n        self.ListenForEvent(engine_ns, engine_sys, "ServerBlockUseEvent", self, self.on_block_use)\n        self.ListenForEvent(engine_ns, engine_sys, "ServerPlayerTryDestroyBlockEvent", self, self.on_destroy_block)\n        self.ListenForEvent(engine_ns, engine_sys, "PlayerTryPutCustomContainerItemServerEvent", self, self.on_container_item)\n\n    def _is_pot(self, name):\n        return isinstance(name, str) and name.startswith(NS + ":") and any(("_" + form) in name for form in FORMS)\n\n    def _parts(self, name):\n        value = name.split(":", 1)[-1]\n        for tier in ("mega", "ultra", "elite", "regular"):\n            prefix = tier + "_"\n            if value.startswith(prefix):\n                body = value[len(prefix):]\n                for form in FORMS:\n                    suffix = "_" + form\n                    if body.endswith(suffix):\n                        return tier, body[:-len(suffix)], form\n        return None, None, None\n\n    def _pos(self, args):\n        if "posX" in args:\n            return (args.get("posX"), args.get("posY"), args.get("posZ"))\n        return (args.get("x"), args.get("y"), args.get("z"))\n\n    def _dim(self, args):\n        return args.get("dimension", args.get("dimensionId", 0))\n\n    def _data(self, dim, pos):\n        if None in pos:\n            return None\n        comp = serverApi.GetEngineCompFactory().CreateBlockEntityData(self.level_id)\n        return comp.GetBlockEntityData(dim, pos)\n\n    def _ensure(self, data, tier, form):\n        if data is None:\n            return None\n        if not isinstance(data, dict):\n            return None\n        data.setdefault("schema", 1)\n        data.setdefault("tier", tier)\n        data.setdefault("form", "hopper" if form == "hopper_botany_pot" else "basic")\n        data.setdefault("soil", "")\n        data.setdefault("seed", "")\n        data.setdefault("elapsed_ticks", 0)\n        data.setdefault("ready", False)\n        data.setdefault("outputs", [])\n        slots = data.setdefault("slots", {})\n        for key in ("0", "1"):\n            slots.setdefault(key, None)\n        if form == "hopper_botany_pot":\n            slots.setdefault("2", None)\n            for index in range(3, 15):\n                slots.setdefault(str(index), None)\n        return data\n\n    @staticmethod\n    def _item_name(item):\n        if not item:\n            return ""\n        if isinstance(item, str):\n            return item\n        if isinstance(item, dict):\n            return item.get("newItemName") or item.get("itemName") or item.get("identifier") or item.get("name") or ""\n        return ""\n\n    @staticmethod\n    def _count(item):\n        if not isinstance(item, dict):\n            return 0\n        return int(item.get("count", item.get("Count", 0)) or 0)\n\n    def _valid_crop(self, soil, seed):\n        entry = CROPS.get(seed)\n        return entry is not None and soil in entry["soil"]\n\n    def _slot_item(self, data, slot):\n        return data.get("slots", {}).get(str(slot))\n\n    def _set_slot(self, data, slot, item):\n        data.setdefault("slots", {})[str(slot)] = item\n\n    def on_place_block_entity(self, args):\n        name = args.get("blockName", "")\n        tier, material, form = self._parts(name)\n        if tier is None:\n            return\n        data = self._data(self._dim(args), self._pos(args))\n        self._ensure(data, tier, form)\n\n    def on_container_item(self, args):\n        name = args.get("blockName", args.get("containerName", ""))\n        tier, material, form = self._parts(name)\n        if tier is None:\n            return\n        pos = self._pos(args)\n        data = self._data(self._dim(args), pos)\n        if data is None:\n            return\n        data = self._ensure(data, tier, form)\n        slot = args.get("slot", args.get("slotId", args.get("containerSlot")))\n        try:\n            slot = int(slot)\n        except (TypeError, ValueError):\n            return\n        item = args.get("item", args.get("toItem", args.get("newItem")))\n        item_name = self._item_name(item)\n        allowed = True\n        if slot == 0:\n            allowed = item_name == "" or any(item_name == value for entry in CROPS.values() for value in entry["soil"])\n        elif slot == 1:\n            allowed = item_name == "" or item_name in CROPS\n        elif slot == 2 and form == "hopper_botany_pot":\n            allowed = item_name == "" or item_name in ("minecraft:wooden_hoe", "minecraft:stone_hoe", "minecraft:iron_hoe", "minecraft:golden_hoe", "minecraft:diamond_hoe", "minecraft:netherite_hoe")\n        if not allowed:\n            args["ret"] = False\n            return\n        self._set_slot(data, slot, item if item_name else None)\n        if slot == 0:\n            data["soil"] = item_name\n        elif slot == 1:\n            data["seed"] = item_name\n            data["elapsed_ticks"] = 0\n            data["ready"] = False\n\n    def _merge_output(self, data, item_name, count):\n        slots = data.setdefault("slots", {})\n        remaining = count\n        for index in range(3, 15):\n            item = slots.get(str(index))\n            if item and self._item_name(item) == item_name and self._count(item) < 64:\n                add = min(64 - self._count(item), remaining)\n                item["count"] = self._count(item) + add\n                remaining -= add\n                if remaining == 0:\n                    return True\n        for index in range(3, 15):\n            if not slots.get(str(index)):\n                add = min(64, remaining)\n                slots[str(index)] = {"itemName": item_name, "count": add, "auxValue": 0}\n                remaining -= add\n                if remaining == 0:\n                    return True\n        return remaining == 0\n\n    def _produce(self, data, tier, form, player_id=None, dim=0, pos=(0, 0, 0)):\n        seed = data.get("seed", "")\n        entry = CROPS.get(seed)\n        if not entry:\n            return False\n        multiplier = TIERS[tier][1]\n        drops = [(name, count * multiplier) for name, count in entry["drops"]]\n        if form == "hopper_botany_pot":\n            if not all(self._can_accept_output(data, name, count) for name, count in drops):\n                return False\n            for name, count in drops:\n                self._merge_output(data, name, count)\n        else:\n            if player_id is not None:\n                item_comp = serverApi.GetEngineCompFactory().CreateItem(player_id)\n                for name, count in drops:\n                    item_comp.SpawnItemToPlayerInv({"itemName": name, "count": count, "auxValue": 0}, player_id)\n            else:\n                item_comp = serverApi.GetEngineCompFactory().CreateItem(self.level_id)\n                for name, count in drops:\n                    item_comp.SpawnItemToLevel({"itemName": name, "count": count, "auxValue": 0}, dim, pos)\n        data["ready"] = False\n        data["elapsed_ticks"] = 0\n        return True\n\n    def _can_accept_output(self, data, item_name, count):\n        slots = data.setdefault("slots", {})\n        remaining = count\n        for index in range(3, 15):\n            item = slots.get(str(index))\n            if item and self._item_name(item) == item_name:\n                remaining -= max(0, 64 - self._count(item))\n            elif not item:\n                remaining -= 64\n            if remaining <= 0:\n                return True\n        return False\n\n    def on_block_entity_tick(self, args):\n        name = args.get("blockName", "")\n        if not self._is_pot(name):\n            block = serverApi.GetEngineCompFactory().CreateBlockInfo(self.level_id).GetBlockNew(self._pos(args), self._dim(args))\n            name = block.get("name", "") if block else ""\n        tier, material, form = self._parts(name)\n        if tier is None:\n            return\n        data = self._data(self._dim(args), self._pos(args))\n        data = self._ensure(data, tier, form)\n        if data is None or data.get("ready"):\n            return\n        soil = data.get("soil") or self._item_name(self._slot_item(data, 0))\n        seed = data.get("seed") or self._item_name(self._slot_item(data, 1))\n        data["soil"], data["seed"] = soil, seed\n        if not self._valid_crop(soil, seed):\n            return\n        data["elapsed_ticks"] = int(data.get("elapsed_ticks", 0)) + 1\n        target = max(1, int(BASE_TICKS / TIERS[tier][0]))\n        if data["elapsed_ticks"] >= target:\n            if form == "hopper_botany_pot":\n                drops = CROPS[seed]["drops"]\n                if all(self._can_accept_output(data, item, count * TIERS[tier][1]) for item, count in drops):\n                    for item, count in drops:\n                        self._merge_output(data, item, count * TIERS[tier][1])\n                    data["elapsed_ticks"] = 0\n            else:\n                data["ready"] = True\n\n    def on_block_use(self, args):\n        name = args.get("blockName", "")\n        tier, material, form = self._parts(name)\n        if tier is None or form == "hopper_botany_pot":\n            return\n        data = self._data(self._dim(args), self._pos(args))\n        if data is None or not data.get("ready"):\n            return\n        if self._produce(data, tier, form, args.get("playerId"), self._dim(args), self._pos(args)):\n            args["ret"] = True\n\n    def on_destroy_block(self, args):\n        name = args.get("blockName", "")\n        tier, material, form = self._parts(name)\n        if tier is None:\n            return\n        data = self._data(self._dim(args), self._pos(args))\n        if not data:\n            return\n        player_id = args.get("playerId")\n        item_comp = serverApi.GetEngineCompFactory().CreateItem(player_id or self.level_id)\n        for item in data.get("slots", {}).values():\n            if item:\n                item_comp.SpawnItemToLevel(item, self._dim(args), self._pos(args))\n        if data.get("ready") and data.get("seed") in CROPS:\n            for item_name, count in CROPS[data["seed"]]["drops"]:\n                item_comp.SpawnItemToLevel({"itemName": item_name, "count": count * TIERS[tier][1], "auxValue": 0}, self._dim(args), self._pos(args))\n''')


def metadata() -> None:
    path = ROOT / "studio.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["CodeEnable"] = True
    data["EditName"] = "Botany Pots Tiers"
    data["NameSpace"] = NAMESPACE
    write_json(path, data)
    source_license = SOURCE / "LICENSE"
    bundled_license = ROOT / "LICENSE-Botany-Pots-Tiers.txt"
    if source_license.exists():
        shutil.copyfile(source_license, bundled_license)
    if not bundled_license.exists():
        raise FileNotFoundError("Missing Botany Pots Tiers license source")
    shutil.copyfile(bundled_license, RP / "LICENSE-Botany-Pots-Tiers.txt")


def main() -> None:
    reset_pack(BP)
    reset_pack(RP)
    # MC Studio uses the behavior-pack entities directory as a lightweight
    # runtime probe, even when the addon does not define custom entities.
    (BP / "entities").mkdir(parents=True, exist_ok=True)
    manifest()
    geometry()
    texture_registry()
    blocks_and_loot()
    items_and_tags()
    recipes()
    language()
    ui()
    creative_groups()
    scripts()
    metadata()
    print("generated", 4 * len(MATERIALS) * len(FORMS), "blocks", len(MATERIALS), "materials")


if __name__ == "__main__":
    main()
