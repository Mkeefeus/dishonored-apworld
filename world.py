from collections.abc import Mapping
from typing import Any

from worlds.AutoWorld import World

from . import constants, items, locations, regions, rules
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

    def set_rules(self) -> None:
        rules.set_rules(self)

    def fill_slot_data(self) -> Mapping[str, Any]:
        settings = self.options.as_dict(
            "location_groups",
            "power_unlocks",
            "randomize_blink",
            "randomize_heart",
            "mission_gating",
            "goal",
            "death_link",
            toggles_as_bools=True,
        )
        settings["location_groups"] = sorted(set(settings["location_groups"]) | {"mission_completion"})
        settings["power_unlocks"] = self.options.power_unlocks.current_key
        settings["mission_gating"] = self.options.mission_gating.current_key
        settings["goal"] = self.options.goal.current_key

        return {"format": constants.SLOT_DATA_FORMAT, "contract_format": constants.CONTRACT_FORMAT, "options": settings}
