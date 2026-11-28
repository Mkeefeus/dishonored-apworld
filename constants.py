from enum import StrEnum


class Regions(StrEnum):
    MENU = "Menu"
    PRISON = "Prison"
    OVERSEER = "Overseer"


class Events(StrEnum):
    PRISON_COMPLETED = "Prison Completed"
    OVERSEER_COMPLETED = "Overseer Completed"


class Connections(StrEnum):
    MENU_TO_PRISON = "Menu to Prison"
    PRISON_TO_OVERSEER = "Prison to Overseer"


EVENT_TO_LOCATION_ID = {Events.PRISON_COMPLETED: 10000, Events.OVERSEER_COMPLETED: 10013}

SLOT_DATA_FORMAT = 1
CONTRACT_FORMAT = 1
