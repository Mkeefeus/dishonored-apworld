# ruff: noqa: RUF012
from Options import OptionError

from ..data import ITEMS_BY_NAME
from .bases import DishonoredTestBase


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
