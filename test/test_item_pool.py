# ruff: noqa: RUF012
from unittest import TestCase

from Options import OptionError

from ..data import ITEMS, ITEMS_BY_KEY, ITEMS_BY_NAME, LOCATIONS, LOCATIONS_BY_NAME
from ..items import get_charm_copies
from ..locations import LOCATION_NAME_GROUPS
from ..regions import is_location_enabled
from .bases import DishonoredTestBase

DLC_LOCATIONS = [location for location in LOCATIONS if location.dlc]
DLC_CHARMS = {location.vanilla_item for location in DLC_LOCATIONS if location.vanilla_item}


class TestDefaultPool(DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "randomize_blink": False,
        "mission_gating": "none",
    }

    def test_pool_fills_every_location(self) -> None:
        unfilled = self.multiworld.get_unfilled_locations(self.player)
        self.assertEqual(len(self.multiworld.itempool), len(unfilled))

    def test_one_blink_because_the_first_is_free(self) -> None:
        self.assertEqual(self.pool_count("Progressive Blink"), 1)

    def test_both_agility_ranks_fit(self) -> None:
        self.assertEqual(self.pool_count("Progressive Agility"), 2)

    def test_no_mission_access_without_gating(self) -> None:
        self.assertEqual(self.pool_count("Mission Access: Overseer"), 0)

    def test_only_logic_powers_are_progression(self) -> None:
        powers = [item for item in self.multiworld.itempool if ITEMS_BY_NAME[item.name].group == "powers"]
        for item in powers:
            with self.subTest(item.name):
                self.assertEqual(item.advancement, item.name in ("Progressive Blink", "Progressive Agility"))


class TestRandomizedBlinkPool(DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "randomize_blink": True,
    }

    def test_two_blinks(self) -> None:
        self.assertEqual(self.pool_count("Progressive Blink"), 2)


class TestRunesModePool(DishonoredTestBase):
    options = {
        "power_unlocks": "runes",
        "randomize_blink": True,
    }

    def test_randomized_blink_is_forced_off(self) -> None:
        self.assertFalse(self.world.options.randomize_blink)

    def test_no_power_items(self) -> None:
        powers = [item.name for item in self.multiworld.itempool if ITEMS_BY_NAME[item.name].group == "powers"]
        self.assertEqual(powers, [])


class TestReplayGatingPool(DishonoredTestBase):
    options = {"mission_gating": "replays"}

    def test_one_mission_access(self) -> None:
        self.assertEqual(self.pool_count("Mission Access: Overseer"), 1)


class TestCharmPool(DishonoredTestBase):
    options = {"power_unlocks": "items"}

    def test_charms_do_not_push_out_powers_or_weapons(self) -> None:
        groups = [ITEMS_BY_NAME[item.name].group for item in self.multiworld.itempool]
        self.assertEqual(groups.count("powers"), 19)
        self.assertEqual(groups.count("weapons"), 4)

    def test_one_charm_for_each_charm_location(self) -> None:
        names = [location.name for location in self.multiworld.get_unfilled_locations(self.player)]
        charm_locations = [name for name in names if name in LOCATION_NAME_GROUPS["charms"]]
        charms = [item for item in self.multiworld.itempool if ITEMS_BY_NAME[item.name].group == "charms"]
        self.assertGreater(len(charm_locations), 0)
        self.assertEqual(len(charms), len(charm_locations))

    def test_filler_is_left(self) -> None:
        classes = [ITEMS_BY_NAME[item.name].classification for item in self.multiworld.itempool]
        self.assertIn("filler", classes)

    def test_no_charm_has_too_many_copies(self) -> None:
        for item in ITEMS:
            if item.group == "charms":
                with self.subTest(item.name):
                    self.assertLessEqual(self.pool_count(item.name), item.max_count or 1)

    def test_no_dlc_charms_by_default(self) -> None:
        self.assertEqual([item.name for item in self.multiworld.itempool if ITEMS_BY_NAME[item.name].dlc], [])


class TestCharmCopies(TestCase):
    # A seed only has room for some of the charms, so these check the full list the seed picks from
    def test_without_the_dlc(self) -> None:
        charms = get_charm_copies(set())
        self.assertEqual(len(charms), 35)
        self.assertEqual([charm.name for charm in charms if charm.dlc], [])

    def test_with_the_dlc(self) -> None:
        charms = get_charm_copies(DLC_CHARMS)
        self.assertEqual(len(charms), 47)
        self.assertEqual(len([charm for charm in charms if charm.dlc]), 12)

    def test_progressive_charms_have_two_copies(self) -> None:
        names = [charm.name for charm in get_charm_copies(DLC_CHARMS)]
        for name in set(names):
            with self.subTest(name):
                self.assertEqual(names.count(name), 2 if name.startswith("Progressive ") else 1)

    def test_only_the_dlc_charms_asked_for(self) -> None:
        charms = get_charm_copies({"charm_fixed_11"})
        self.assertEqual([charm.name for charm in charms if charm.dlc], ["Raven"])

    def test_every_dlc_charm_has_one_location(self) -> None:
        dlc_items = sorted(item.key for item in ITEMS if item.dlc)
        self.assertEqual(sorted(location.vanilla_item or "" for location in DLC_LOCATIONS), dlc_items)
        for location in DLC_LOCATIONS:
            with self.subTest(location.name):
                self.assertEqual(location.group, "charms")
                self.assertEqual(location.dlc, ITEMS_BY_KEY[location.vanilla_item or ""].dlc)


class DlcCharmChecks:
    """Checks shared by the DLC tests below. Not a test case on its own."""

    expect_locations: bool

    def test_dlc_locations_follow_the_options(self: DishonoredTestBase) -> None:
        for location in DLC_LOCATIONS:
            with self.subTest(location.name):
                self.assertEqual(is_location_enabled(location, self.world.options), self.expect_locations)

    def test_dlc_charms_are_only_items_if_they_are_locations(self: DishonoredTestBase) -> None:
        spots = [spot.name for spot in self.multiworld.get_unfilled_locations(self.player)]
        in_seed = {LOCATIONS_BY_NAME[name].vanilla_item for name in spots}
        for item in self.multiworld.itempool:
            if ITEMS_BY_NAME[item.name].dlc:
                with self.subTest(item.name):
                    self.assertIn(ITEMS_BY_NAME[item.name].key, in_seed)


class TestDlcOn(DlcCharmChecks, DishonoredTestBase):
    options = {"power_unlocks": "runes", "void_walkers_arsenal": True}
    expect_locations = True


class TestDlcOff(DlcCharmChecks, DishonoredTestBase):
    options = {"power_unlocks": "runes", "void_walkers_arsenal": False}
    expect_locations = False


class TestDlcOnWithoutCharmLocations(DlcCharmChecks, DishonoredTestBase):
    options = {
        "power_unlocks": "runes",
        "void_walkers_arsenal": True,
        "location_groups": ["runes", "special_actions"],
    }
    expect_locations = False


class TestNoCharmsWithoutCharmLocations(DishonoredTestBase):
    options = {
        "power_unlocks": "runes",
        "void_walkers_arsenal": True,
        "location_groups": ["runes", "special_actions"],
    }

    def test_no_charm_items(self) -> None:
        charms = [item.name for item in self.multiworld.itempool if ITEMS_BY_NAME[item.name].group == "charms"]
        self.assertEqual(charms, [])


class TestNoLocationGroupsInRunesMode(DishonoredTestBase):
    options = {
        "power_unlocks": "runes",
        "location_groups": [],
    }

    def test_only_mission_completion_remains(self) -> None:
        names = {location.name for location in self.multiworld.get_unfilled_locations(self.player)}
        self.assertEqual(names, {"Prison - Complete", "Overseer - Complete"})


class TestTooFewLocations(DishonoredTestBase):
    # Three required items (Blink, Agility, Mission Access) for the two mission completion locations
    options = {
        "power_unlocks": "items",
        "randomize_blink": False,
        "mission_gating": "missions",
        "location_groups": [],
    }
    auto_construct = False  # generation is meant to fail, so the test starts it itself

    def test_generation_raises_option_error(self) -> None:
        with self.assertRaises(OptionError):
            self.world_setup()
