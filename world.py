from worlds.AutoWorld import World

from . import items, locations, regions
from .options import DishonoredOptions


class DishonoredWorld(World):
    game = "Dishonored"
    options_dataclass = DishonoredOptions
    options: DishonoredOptions
    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_groups = items.ITEM_NAME_GROUPS
    location_name_groups = locations.LOCATION_NAME_GROUPS

    def create_item(self, name: str) -> items.DishonoredItem:
        return items.create_item(name, self.player)

    def get_filler_item_name(self) -> str:
        return self.random.choice(items.FILLER_NAMES)

    def create_regions(self) -> None:
        regions.create_regions(self)

    def generate_early(self) -> None:
        if self.options.power_unlocks != self.options.power_unlocks.option_items:
            self.options.randomize_blink.value = 0

    def create_items(self) -> None:
        items.create_item_pool(self)
