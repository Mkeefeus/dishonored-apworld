from dataclasses import dataclass

from Options import Choice, DeathLink, OptionSet, PerGameCommonOptions, Toggle

from .locations import LOCATION_NAME_GROUPS


class LocationGroups(OptionSet):
    """Location groups included as locations for multiworld items. Mission completion is always a location"""

    display_name = "Location Groups"
    valid_keys = frozenset(LOCATION_NAME_GROUPS)
    default = valid_keys


class PowerUnlocks(Choice):
    """Whether powers are unlocked as progressive multiworld items,
    or runes are put into the item pool to be spent as normal."""

    display_name = "Power Unlocks"
    option_runes = 0
    option_items = 1
    default = option_items


class RandomizeBlink(Toggle):
    """Whether or not to randomize blink level 1 as a multiworld item.
    If enabled, the outsider dream will be skipped.
    Requires power_unlocks to be set to items."""

    display_name = "Randomize Blink"


class RandomizeHeart(Toggle):
    """Whether or not to randomize the heart as a multiworld item"""

    display_name = "Randomize Heart"


class VoidWalkersArsenal(Toggle):
    """Whether the Void Walker's Arsenal bone charms in the hub are locations, and can be in the item pool.
    Only enable this if you own the DLC.
    Requires location_groups to include charms."""

    display_name = "Void Walker's Arsenal"


class MissionGating(Choice):
    """Should missions and or mission replays be gated behind a multiworld item?"""

    display_name = "Mission Gating"
    option_none = 0
    option_replays = 1
    option_missions = 2
    default = option_none


class Goal(Choice):
    """Goal for completion"""

    display_name = "Goal"
    option_rescue_emily = 1
    default = option_rescue_emily


@dataclass
class DishonoredOptions(PerGameCommonOptions):
    location_groups: LocationGroups
    power_unlocks: PowerUnlocks
    randomize_blink: RandomizeBlink
    randomize_heart: RandomizeHeart
    void_walkers_arsenal: VoidWalkersArsenal
    mission_gating: MissionGating
    goal: Goal
    death_link: DeathLink
