# -*- coding: utf-8 -*-
from __future__ import division

from mod.server.system.serverSystem import ServerSystem
import mod.server.extraServerApi as serverApi


NS = "botanypotstiers"
TIERS = {"regular": (1, 1), "elite": (2, 2), "ultra": (6, 3), "mega": (10, 4)}
FORMS = ("botany_pot", "hopper_botany_pot", "waxed_botany_pot")
BASE_TICKS = 30 * 20
HARVEST_TOOLS = (
    "minecraft:wooden_hoe", "minecraft:stone_hoe", "minecraft:iron_hoe",
    "minecraft:golden_hoe", "minecraft:diamond_hoe", "minecraft:netherite_hoe",
    "minecraft:shears",
)

# Vanilla crops supported by the standalone pack. Soil values are item ids used in slot 0.
CROPS = {
    "minecraft:wheat_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:wheat", 1), ("minecraft:wheat_seeds", 1))},
    "minecraft:carrot": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:carrot", 1),)},
    "minecraft:potato": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:potato", 1),)},
    "minecraft:beetroot_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:beetroot", 1), ("minecraft:beetroot_seeds", 1))},
    "minecraft:pumpkin_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:pumpkin", 1), ("minecraft:pumpkin_seeds", 1))},
    "minecraft:melon_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:melon", 3), ("minecraft:melon_seeds", 1))},
    "minecraft:torchflower_seeds": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:torchflower", 1), ("minecraft:torchflower_seeds", 1))},
    "minecraft:pitcher_pod": {"soil": ("minecraft:dirt", "minecraft:farmland"), "drops": (("minecraft:pitcher_plant", 1), ("minecraft:pitcher_pod", 1))},
    "minecraft:nether_wart": {"soil": ("minecraft:soul_sand",), "drops": (("minecraft:nether_wart", 2),)},
    "minecraft:cocoa_beans": {"soil": ("minecraft:jungle_log", "minecraft:dirt"), "drops": (("minecraft:cocoa_beans", 3),)},
    "minecraft:sugar_cane": {"soil": ("minecraft:dirt", "minecraft:sand", "minecraft:grass_block"), "drops": (("minecraft:sugar_cane", 1),)},
    "minecraft:cactus": {"soil": ("minecraft:sand", "minecraft:red_sand"), "drops": (("minecraft:cactus", 1),)},
    "minecraft:bamboo": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:sand"), "drops": (("minecraft:bamboo", 1),)},
    "minecraft:kelp": {"soil": ("minecraft:sand", "minecraft:gravel", "minecraft:dirt"), "drops": (("minecraft:kelp", 1),)},
    "minecraft:seagrass": {"soil": ("minecraft:sand", "minecraft:gravel", "minecraft:dirt"), "drops": (("minecraft:seagrass", 1),)},
    "minecraft:sweet_berries": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:sweet_berries", 2),)},
    "minecraft:glow_berries": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:glow_berries", 2),)},
    "minecraft:chorus_flower": {"soil": ("minecraft:end_stone",), "drops": (("minecraft:chorus_fruit", 1), ("minecraft:chorus_flower", 1))},
    "minecraft:red_mushroom": {"soil": ("minecraft:dirt", "minecraft:mycelium", "minecraft:podzol"), "drops": (("minecraft:red_mushroom", 1),)},
    "minecraft:brown_mushroom": {"soil": ("minecraft:dirt", "minecraft:mycelium", "minecraft:podzol"), "drops": (("minecraft:brown_mushroom", 1),)},
    "minecraft:vine": {"soil": ("minecraft:dirt", "minecraft:stone"), "drops": (("minecraft:vine", 1),)},
    "minecraft:oak_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:oak_sapling", 1),)},
    "minecraft:spruce_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:spruce_sapling", 1),)},
    "minecraft:birch_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:birch_sapling", 1),)},
    "minecraft:jungle_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:jungle_sapling", 1),)},
    "minecraft:acacia_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:acacia_sapling", 1),)},
    "minecraft:dark_oak_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:dark_oak_sapling", 1),)},
    "minecraft:cherry_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:cherry_sapling", 1),)},
    "minecraft:mangrove_propagule": {"soil": ("minecraft:dirt", "minecraft:mud", "minecraft:grass_block"), "drops": (("minecraft:mangrove_propagule", 1),)},
    "minecraft:pale_oak_sapling": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:podzol"), "drops": (("minecraft:pale_oak_sapling", 1),)},
    "minecraft:azalea": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:rooted_dirt"), "drops": (("minecraft:azalea", 1),)},
    "minecraft:flowering_azalea": {"soil": ("minecraft:dirt", "minecraft:grass_block", "minecraft:rooted_dirt"), "drops": (("minecraft:flowering_azalea", 1),)},
    "minecraft:crimson_fungus": {"soil": ("minecraft:crimson_nylium", "minecraft:warped_nylium", "minecraft:soul_soil"), "drops": (("minecraft:crimson_fungus", 1),)},
    "minecraft:warped_fungus": {"soil": ("minecraft:crimson_nylium", "minecraft:warped_nylium", "minecraft:soul_soil"), "drops": (("minecraft:warped_fungus", 1),)},
    "minecraft:nether_sprouts": {"soil": ("minecraft:crimson_nylium", "minecraft:warped_nylium"), "drops": (("minecraft:nether_sprouts", 1),)},
    "minecraft:dandelion": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:dandelion", 1),)},
    "minecraft:poppy": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:poppy", 1),)},
    "minecraft:blue_orchid": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:blue_orchid", 1),)},
    "minecraft:allium": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:allium", 1),)},
    "minecraft:azure_bluet": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:azure_bluet", 1),)},
    "minecraft:red_tulip": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:red_tulip", 1),)},
    "minecraft:orange_tulip": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:orange_tulip", 1),)},
    "minecraft:white_tulip": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:white_tulip", 1),)},
    "minecraft:pink_tulip": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:pink_tulip", 1),)},
    "minecraft:oxeye_daisy": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:oxeye_daisy", 1),)},
    "minecraft:cornflower": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:cornflower", 1),)},
    "minecraft:lily_of_the_valley": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:lily_of_the_valley", 1),)},
    "minecraft:wither_rose": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:wither_rose", 1),)},
    "minecraft:spore_blossom": {"soil": ("minecraft:dirt", "minecraft:grass_block"), "drops": (("minecraft:spore_blossom", 1),)},
}
SOILS = tuple(sorted(set(soil for crop in CROPS.values() for soil in crop["soil"])))


class BotanyPotsTiersServerSystem(ServerSystem):
    def __init__(self, namespace, system_name):
        ServerSystem.__init__(self, namespace, system_name)
        self.level_id = serverApi.GetLevelId()
        engine_ns = serverApi.GetEngineNamespace()
        engine_sys = serverApi.GetEngineSystemName()
        self.ListenForEvent(engine_ns, engine_sys, "ServerBlockEntityTickEvent", self, self.on_block_entity_tick)
        self.ListenForEvent(engine_ns, engine_sys, "ServerPlaceBlockEntityEvent", self, self.on_place_block_entity)
        self.ListenForEvent(engine_ns, engine_sys, "ServerBlockUseEvent", self, self.on_block_use)
        self.ListenForEvent(engine_ns, engine_sys, "ServerPlayerTryDestroyBlockEvent", self, self.on_destroy_block)
        self.ListenForEvent(engine_ns, engine_sys, "PlayerTryPutCustomContainerItemServerEvent", self, self.on_container_item)
        self.ListenForEvent(engine_ns, engine_sys, "PlayerTryAddCustomContainerItemServerEvent", self, self.on_container_item)

    def _parts(self, name):
        if not isinstance(name, str):
            return None, None, None
        value = name.split(":", 1)[-1]
        for tier in ("mega", "ultra", "elite", "regular"):
            prefix = tier + "_"
            if not value.startswith(prefix):
                continue
            body = value[len(prefix):]
            for form in FORMS:
                suffix = "_" + form
                if body.endswith(suffix):
                    return tier, body[:-len(suffix)], form
        return None, None, None

    def _pos(self, args):
        if "posX" in args:
            return (args.get("posX"), args.get("posY"), args.get("posZ"))
        return (args.get("x"), args.get("y"), args.get("z"))

    def _dim(self, args):
        return args.get("dimension", args.get("dimensionId", 0))

    def _data(self, dim, pos):
        if None in pos:
            return None
        try:
            return serverApi.GetEngineCompFactory().CreateBlockEntityData(self.level_id).GetBlockEntityData(dim, pos)
        except Exception:
            return None

    @staticmethod
    def _data_get(data, key, default=None):
        """Read a BlockEntityData proxy or a normal dict without using .get()."""
        if data is None:
            return default
        try:
            value = data[key]
        except (AttributeError, KeyError, TypeError, IndexError):
            return default
        return default if value is None else value

    def _ensure(self, data, tier, form):
        # GetBlockEntityData returns a dict-like proxy, not an actual dict.
        # It supports direct item access/assignment but not dict.setdefault or
        # dict.get, which would otherwise crash event callbacks at runtime.
        if data is None:
            return None
        defaults = {
            "schema": 1,
            "tier": tier,
            "form": "hopper" if form == "hopper_botany_pot" else "basic",
            "soil": "",
            "seed": "",
            "elapsed_ticks": 0,
            "ready": False,
            "outputs": [],
        }
        try:
            for key, value in defaults.items():
                if self._data_get(data, key) is None:
                    data[key] = value
        except (AttributeError, KeyError, TypeError, IndexError):
            return None
        return data

    @staticmethod
    def _item_name(item):
        if not item:
            return ""
        if isinstance(item, str):
            return item
        if isinstance(item, dict):
            return item.get("newItemName") or item.get("itemName") or item.get("identifier") or item.get("name") or ""
        return ""

    @staticmethod
    def _count(item):
        if not isinstance(item, dict):
            return 0
        try:
            return int(item.get("count", item.get("Count", 0)) or 0)
        except (TypeError, ValueError):
            return 0

    def _container_item(self, pos, slot, dim):
        try:
            return serverApi.GetEngineCompFactory().CreateItem(self.level_id).GetContainerItem(pos, slot, dim, True)
        except Exception:
            return None

    def _set_container_item(self, pos, slot, dim, item):
        try:
            return serverApi.GetEngineCompFactory().CreateItem(self.level_id).SpawnItemToContainer(item, slot, pos, dim)
        except Exception:
            return False

    def _sync_inputs(self, data, pos, dim, form):
        soil = self._item_name(self._container_item(pos, 0, dim))
        seed = self._item_name(self._container_item(pos, 1, dim))
        if soil != self._data_get(data, "soil") or seed != self._data_get(data, "seed"):
            data["elapsed_ticks"] = 0
            data["ready"] = False
        data["soil"] = soil
        data["seed"] = seed
        if form == "hopper_botany_pot":
            data["tool"] = self._item_name(self._container_item(pos, 2, dim))
        return soil, seed

    def _valid_crop(self, soil, seed):
        entry = CROPS.get(seed)
        return entry is not None and soil in entry["soil"]

    def _valid_container_event(self, args):
        if args.get("collectionType") not in (None, "netease_container"):
            return True
        collection = args.get("collectionName", "")
        marker = "block." + NS + "."
        if not collection.startswith(marker):
            return True
        name = NS + ":" + collection[len(marker):]
        tier, material, form = self._parts(name)
        if tier is None:
            return True
        try:
            slot = int(args.get("collectionIndex"))
        except (TypeError, ValueError):
            args["cancel"] = True
            return False
        item_name = self._item_name(args.get("itemDict"))
        allowed = False
        if slot == 0:
            allowed = item_name in SOILS
        elif slot == 1:
            allowed = item_name in CROPS
        elif slot == 2 and form == "hopper_botany_pot":
            allowed = item_name in HARVEST_TOOLS
        if not allowed:
            args["cancel"] = True
        return allowed

    def on_container_item(self, args):
        self._valid_container_event(args)

    def on_place_block_entity(self, args):
        tier, material, form = self._parts(args.get("blockName", ""))
        if tier is not None:
            self._ensure(self._data(self._dim(args), self._pos(args)), tier, form)

    def _simulate_capacity(self, pos, dim, drops):
        slots = []
        for index in range(3, 15):
            item = self._container_item(pos, index, dim)
            slots.append([self._item_name(item), self._count(item) if item else 0])
        for item_name, count in drops:
            remaining = count
            for slot in slots:
                if slot[0] == item_name and slot[1] < 64:
                    amount = min(64 - slot[1], remaining)
                    slot[1] += amount
                    remaining -= amount
            for slot in slots:
                if not slot[0] and remaining:
                    amount = min(64, remaining)
                    slot[0], slot[1] = item_name, amount
                    remaining -= amount
            if remaining:
                return False
        return True

    def _merge_output(self, pos, dim, item_name, count):
        remaining = count
        for index in range(3, 15):
            item = self._container_item(pos, index, dim)
            if item and self._item_name(item) == item_name and self._count(item) < 64:
                amount = min(64 - self._count(item), remaining)
                replacement = {"itemName": item_name, "auxValue": 0, "count": self._count(item) + amount}
                if not self._set_container_item(pos, index, dim, replacement):
                    return False
                remaining -= amount
                if not remaining:
                    return True
        for index in range(3, 15):
            if not self._container_item(pos, index, dim) and remaining:
                amount = min(64, remaining)
                if not self._set_container_item(pos, index, dim, {"itemName": item_name, "auxValue": 0, "count": amount}):
                    return False
                remaining -= amount
                if not remaining:
                    return True
        return not remaining

    def _refresh_outputs(self, data, pos, dim):
        outputs = []
        for index in range(3, 15):
            item_name = self._item_name(self._container_item(pos, index, dim))
            if item_name:
                outputs.append(item_name)
        data["outputs"] = outputs

    def _produce_manual(self, data, tier, player_id, dim, pos):
        entry = CROPS.get(self._data_get(data, "seed", ""))
        if not entry:
            return False
        drops = [(name, count * TIERS[tier][1]) for name, count in entry["drops"]]
        item_comp = serverApi.GetEngineCompFactory().CreateItem(player_id or self.level_id)
        for name, count in drops:
            if player_id is not None:
                item_comp.SpawnItemToPlayerInv({"itemName": name, "count": count, "auxValue": 0}, player_id)
            else:
                item_comp.SpawnItemToLevel({"itemName": name, "count": count, "auxValue": 0}, dim, pos)
        data["ready"] = False
        data["elapsed_ticks"] = 0
        return True

    def on_block_entity_tick(self, args):
        tier, material, form = self._parts(args.get("blockName", ""))
        if tier is None:
            return
        pos = self._pos(args)
        dim = self._dim(args)
        data = self._ensure(self._data(dim, pos), tier, form)
        if data is None:
            return
        soil, seed = self._sync_inputs(data, pos, dim, form)
        if self._data_get(data, "ready", False) or not self._valid_crop(soil, seed):
            return
        if form == "hopper_botany_pot" and self._data_get(data, "tool") not in HARVEST_TOOLS:
            return
        target = max(1, int(BASE_TICKS / TIERS[tier][0]))
        elapsed = int(self._data_get(data, "elapsed_ticks", 0) or 0)
        if elapsed < target:
            elapsed += 1
            data["elapsed_ticks"] = elapsed
        if elapsed < target:
            return
        drops = [(name, count * TIERS[tier][1]) for name, count in CROPS[seed]["drops"]]
        if form == "hopper_botany_pot":
            if not self._simulate_capacity(pos, dim, drops):
                self._refresh_outputs(data, pos, dim)
                return
            for item_name, count in drops:
                self._merge_output(pos, dim, item_name, count)
            data["elapsed_ticks"] = 0
            self._refresh_outputs(data, pos, dim)
        else:
            data["ready"] = True

    def on_block_use(self, args):
        tier, material, form = self._parts(args.get("blockName", ""))
        if tier is None or form == "hopper_botany_pot":
            return
        pos = self._pos(args)
        dim = self._dim(args)
        data = self._data(dim, pos)
        if data is not None and self._data_get(data, "ready", False):
            if self._produce_manual(data, tier, args.get("playerId"), dim, pos):
                args["cancel"] = True

    def on_destroy_block(self, args):
        name = args.get("fullName", args.get("blockName", ""))
        tier, material, form = self._parts(name)
        if tier is None:
            return
        pos = self._pos(args)
        dim = self._dim(args)
        data = self._data(dim, pos)
        args["spawnResources"] = False
        item_comp = serverApi.GetEngineCompFactory().CreateItem(self.level_id)
        item_comp.SpawnItemToLevel({"itemName": name, "count": 1, "auxValue": 0}, dim, pos)
        if data is None:
            return
        size = 15 if form == "hopper_botany_pot" else 2
        for index in range(size):
            item = self._container_item(pos, index, dim)
            if item:
                item_comp.SpawnItemToLevel(item, dim, pos)
        seed = self._data_get(data, "seed", "")
        if self._data_get(data, "ready", False) and seed in CROPS:
            for item_name, count in CROPS[seed]["drops"]:
                item_comp.SpawnItemToLevel({"itemName": item_name, "count": count * TIERS[tier][1], "auxValue": 0}, dim, pos)
