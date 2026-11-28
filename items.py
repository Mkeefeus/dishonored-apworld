from BaseClasses import Item, ItemClassification

from .data import ITEMS, ITEMS_BY_NAME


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
