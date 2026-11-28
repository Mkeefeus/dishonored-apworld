from typing import TYPE_CHECKING

from BaseClasses import Region

from .data import LOCATIONS_BY_ID, RULES
from .items import DishonoredItem
from .locations import DishonoredLocation

if TYPE_CHECKING:
    from .world import DishonoredWorld


def create_regions(world: "DishonoredWorld") -> None:
    """Define regions (missions) and assign them their locations"""
    menu = Region("Menu", world.player, world.multiworld)
    prison = Region("Prison", world.player, world.multiworld)
    overseer = Region("Overseer", world.player, world.multiworld)
    world.multiworld.regions += [menu, prison, overseer]
    menu.connect(prison, "Menu to Prison")
    prison.connect(overseer, "Prison to Overseer")
    missions = {0: prison, 1: overseer}
    for location_id in RULES:
        location = LOCATIONS_BY_ID[location_id]
        if location.group not in world.options.location_groups.value and location.group != "mission_completion":
            continue
        region = missions[min(location.missions)]
        region.add_locations({location.name: location_id}, DishonoredLocation)
    prison.add_event("Prison Completed", location_type=DishonoredLocation, item_type=DishonoredItem)
    overseer.add_event("Overseer Completed", location_type=DishonoredLocation, item_type=DishonoredItem)
