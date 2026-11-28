from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from Options import OptionError

from .data import ITEMS, ITEMS_BY_NAME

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
    pool: list[DishonoredItem] = []
    options = world.options
    powers_as_items = options.power_unlocks.current_key == "items"
    # Phase 1: All seeds MUST have these items, dependent on settings
    for item in ITEMS:
        if item.key == "power_Blink":
            # If blink is randomized (value = 1) then 2 progressive blinks will exist.
            # Otherwise only one, unless runes are used in which case 0
            copies = options.randomize_blink.value + int(powers_as_items)
        elif item.key == "power_Agility":
            copies = int(powers_as_items)
        elif item.key == "mission_1":
            copies = 1 if options.mission_gating.current_key != "none" else 0
        else:
            copies = 0
        pool.extend(world.create_item(item.name) for _ in range(copies))
    # TODO
    # Check slots remaining before phase 2
    # Phase 2: Optional but non filler/trap items
    # Check slots remaining before phase 3
    # Phase 3: Traps and Filler
    spots = len(world.multiworld.get_unfilled_locations(world.player))

    if len(pool) > spots:
        raise OptionError("More pool items than locations available. Consider adding more location groups")
    pool.extend(_create_filler(world) for _ in range(spots - len(pool)))
    world.multiworld.itempool += pool
