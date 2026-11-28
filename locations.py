from BaseClasses import Location

from .data import LOCATIONS


class DishonoredLocation(Location):
    game = "Dishonored"


LOCATION_NAME_TO_ID: dict[str, int] = {location.name: location.id for location in LOCATIONS}
LOCATION_NAME_GROUPS: dict[str, set[str]] = {}
for location in LOCATIONS:
    LOCATION_NAME_GROUPS.setdefault(location.group, set()).add(location.name)
