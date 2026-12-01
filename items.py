from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from Options import OptionError

from .data import ITEMS, ITEMS_BY_NAME, LOCATIONS_BY_NAME, ItemData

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


def get_charm_copies(dlc_charms: set[str]) -> list[ItemData]:
    """Every bone charm that can be in the pool, with two copies of each progressive one.

    ``dlc_charms`` holds the keys of the DLC charms to include.
    """
    charms: list[ItemData] = []
    for item in ITEMS:
        if item.group == "charms" and (item.dlc is None or item.key in dlc_charms):
            charms.extend([item] * (item.max_count or 1))
    return charms


def create_item_pool(world: "DishonoredWorld") -> None:
    options = world.options
    powers_as_items = options.power_unlocks.current_key == "items"

    # Sort every item's copies into required and optional. Charms are added in phase 3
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

    locations = world.multiworld.get_unfilled_locations(world.player)
    spots = len(locations)
    if len(required) > spots:
        raise OptionError("More pool items than locations available. Consider adding more location groups")

    # Phase 1: required items
    pool = [world.create_item(item.name) for item in required]

    # Phase 2: as many optional items as fit
    world.random.shuffle(optional)
    pool.extend(world.create_item(item.name) for item in optional[: spots - len(pool)])

    # Phase 3: charms, after the optional items so they cannot push those out
    # Charms are only items if they are also locations. If not, their pickups give the game's own charms, which can
    # conflict with these items. A random charm can be in any random pickup, so the limit is one for each charm
    # location. A DLC charm is always in the same pickup, so that pickup has to be a location
    charm_locations = [
        location for location in (LOCATIONS_BY_NAME[spot.name] for spot in locations) if location.group == "charms"
    ]
    charm_limit = len(charm_locations)
    charms = get_charm_copies(
        {location.vanilla_item for location in charm_locations if location.dlc and location.vanilla_item}
    )
    world.random.shuffle(charms)
    pool.extend(world.create_item(item.name) for item in charms[: min(charm_limit, spots - len(pool))])

    # Phase 4: filler TODO traps
    pool.extend(_create_filler(world) for _ in range(spots - len(pool)))
    world.multiworld.itempool += pool
