from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from Options import OptionError

from .data import ITEMS, ITEMS_BY_NAME, ItemData

if TYPE_CHECKING:
    from .world import DishonoredWorld


class DishonoredItem(Item):
    game = "Dishonored"


ITEM_NAME_TO_ID = {item.name: item.id for item in ITEMS}
ITEM_NAME_GROUPS: dict[str, set[str]] = {}
for item in ITEMS:
    ITEM_NAME_GROUPS.setdefault(item.group, set()).add(item.name)
FILLER_NAMES = [item.name for item in ITEMS if item.classification == "filler"]


def create_item(name: str, player: int) -> DishonoredItem:
    data = ITEMS_BY_NAME[name]
    return DishonoredItem(data.name, ItemClassification[data.classification], data.id, player)


def _create_filler(world: "DishonoredWorld") -> DishonoredItem:
    return world.create_item(world.get_filler_item_name())


def create_item_pool(world: "DishonoredWorld") -> None:
    options = world.options
    powers_as_items = options.power_unlocks.current_key == "items"

    # Sort every item's copies into required and optional
    required: list[ItemData] = []
    optional: list[ItemData] = []
    # TODO: add missing non-filler items (final product)
    for item in ITEMS:
        must = 0
        may = 0
        if item.key == "power_Blink":
            # Randomized blink adds rank 1, items mode adds rank 2
            must = options.randomize_blink.value + int(powers_as_items)
        elif item.key == "power_Agility":
            must = int(powers_as_items)  # rank 1
            may = int(powers_as_items)  # rank 2
        elif item.group == "powers":
            may = (item.max_count or 0) if powers_as_items else 0
        elif item.group == "weapons":
            may = 1
        elif item.key == "mission_1":
            must = int(options.mission_gating.current_key != "none")
        required.extend([item] * must)
        optional.extend([item] * may)

    spots = len(world.multiworld.get_unfilled_locations(world.player))
    if len(required) > spots:
        raise OptionError("More pool items than locations available. Consider adding more location groups")

    # Phase 1: required items
    pool = [world.create_item(item.name) for item in required]

    # Phase 2: as many optional items as fit
    world.random.shuffle(optional)
    pool.extend(world.create_item(item.name) for item in optional[: spots - len(pool)])

    # Phase 4: filler TODO traps
    pool.extend(_create_filler(world) for _ in range(spots - len(pool)))
    world.multiworld.itempool += pool
