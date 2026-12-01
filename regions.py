from typing import TYPE_CHECKING

from BaseClasses import Region

from .constants import Connections, Events, Regions
from .data import LOCATIONS_BY_ID, RULES, LocationData
from .items import DishonoredItem
from .locations import DishonoredLocation

if TYPE_CHECKING:
    from .options import DishonoredOptions
    from .world import DishonoredWorld


def is_location_enabled(location: LocationData, options: "DishonoredOptions") -> bool:
    """Whether the player's options allow a location"""
    if location.group not in options.location_groups.value and location.group != "mission_completion":
        return False
    return location.dlc is None or bool(options.void_walkers_arsenal)


def create_regions(world: "DishonoredWorld") -> None:
    """Define regions (missions) and assign them their locations"""
    menu = Region(Regions.MENU, world.player, world.multiworld)
    prison = Region(Regions.PRISON, world.player, world.multiworld)
    overseer = Region(Regions.OVERSEER, world.player, world.multiworld)
    world.multiworld.regions += [menu, prison, overseer]
    menu.connect(prison, Connections.MENU_TO_PRISON)
    prison.connect(overseer, Connections.PRISON_TO_OVERSEER)
    missions = {0: prison, 1: overseer}
    for location_id in RULES:
        location = LOCATIONS_BY_ID[location_id]
        if not is_location_enabled(location, world.options):
            continue
        region = missions[min(location.missions)]
        region.add_locations({location.name: location_id}, DishonoredLocation)
    prison.add_event(Events.PRISON_COMPLETED, location_type=DishonoredLocation, item_type=DishonoredItem)
    overseer.add_event(Events.OVERSEER_COMPLETED, location_type=DishonoredLocation, item_type=DishonoredItem)
