import json
import pkgutil
from dataclasses import dataclass

from .constants import CONTRACT_FORMAT


@dataclass(frozen=True)
class ItemData:
    id: int
    name: str
    key: str
    group: str
    classification: str
    max_count: int | None = None
    unique: bool = False
    dlc: str | None = None


@dataclass(frozen=True)
class LocationData:
    id: int
    name: str
    group: str
    missions: tuple[int, ...]
    hub: bool
    vanilla_item: str | None = None
    dlc: str | None = None


def _load(file_name: str, expected_format: int) -> dict:
    json_data = pkgutil.get_data(__name__, f"contract/{file_name}")
    if json_data is None:
        raise TypeError(f"Failed to load {file_name} from contract JSON")
    parsed_json = json.loads(json_data)
    if parsed_json["format"] != expected_format:
        raise ValueError(f"Invalid format {parsed_json['format']}")
    return parsed_json


_raw_items = _load("items.json", CONTRACT_FORMAT)
ITEMS = tuple(
    ItemData(
        id=entry["id"],
        name=entry["name"],
        key=entry["key"],
        group=entry["group"],
        classification=entry["class"],
        max_count=entry.get("max_count"),
        unique=entry.get("unique", False),
        dlc=entry.get("dlc"),
    )
    for entry in _raw_items["items"]
)

_raw_locations = _load("locations.json", CONTRACT_FORMAT)
LOCATIONS = tuple(
    LocationData(
        id=entry["id"],
        name=entry["name"],
        group=entry["group"],
        missions=tuple(entry["missions"]),
        hub=entry["hub"],
        vanilla_item=entry["vanilla_item"],
        dlc=entry.get("dlc"),
    )
    for entry in _raw_locations["locations"]
)

_raw_logic = _load("logic.json", 4)
# Dictionary of what is required to check a given location
RULES: dict[int, list[str | dict]] = {
    int(location_id): entry["requires"] for location_id, entry in _raw_logic["locations"].items()
}

ITEMS_BY_NAME = {item.name: item for item in ITEMS}
ITEMS_BY_KEY = {item.key: item for item in ITEMS}
LOCATIONS_BY_ID = {location.id: location for location in LOCATIONS}
LOCATIONS_BY_NAME = {location.name: location for location in LOCATIONS}
