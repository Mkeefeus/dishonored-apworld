# ruff: noqa: RUF012
from ..constants import EVENT_TO_LOCATION_ID
from ..data import LOCATIONS_BY_ID
from .bases import DishonoredTestBase


class TestEvents(DishonoredTestBase):
    def test_events_copy_mission_completion_locations(self) -> None:
        for event, location_id in EVENT_TO_LOCATION_ID.items():
            with self.subTest(event):
                self.assertEqual(LOCATIONS_BY_ID[location_id].group, "mission_completion")


class TestRandomizedBlinkLogic(DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "randomize_blink": True,
    }

    def test_only_one_location_needs_blink(self) -> None:
        self.assertAccessDependency(["Overseer - Bone Charm 1"], [["Progressive Blink"]])

    def test_one_blink_is_enough(self) -> None:
        self.sweep()
        self.assertFalse(self.can_reach_location("Overseer - Bone Charm 1"))
        self.collect(self.get_items_by_name("Progressive Blink")[0])
        self.assertTrue(self.can_reach_location("Overseer - Bone Charm 1"))


class TestFreeBlinkLogic(DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "randomize_blink": False,
    }

    def test_blink_location_is_open_from_the_start(self) -> None:
        self.sweep()
        self.assertTrue(self.can_reach_location("Overseer - Bone Charm 1"))


class TestRunesModeLogic(DishonoredTestBase):
    options = {"power_unlocks": "runes"}

    def test_power_requirements_are_met(self) -> None:
        self.sweep()
        self.assertTrue(self.can_reach_location("Overseer - Bone Charm 1"))


class TestNoGatingLogic(DishonoredTestBase):
    options = {"mission_gating": "none"}

    def test_overseer_is_open(self) -> None:
        self.sweep()
        self.assertTrue(self.can_reach_region("Overseer"))
        self.assertBeatable(True)


class TestReplayGatingLogic(DishonoredTestBase):
    options = {"mission_gating": "replays"}

    def test_first_play_of_overseer_is_open(self) -> None:
        self.sweep()
        self.assertTrue(self.can_reach_region("Overseer"))


class TestMissionGatingLogic(DishonoredTestBase):
    options = {"mission_gating": "missions"}

    def test_overseer_needs_mission_access(self) -> None:
        self.sweep()
        self.assertTrue(self.can_reach_region("Prison"))
        self.assertFalse(self.can_reach_region("Overseer"))
        self.assertBeatable(False)

        self.collect_by_name("Mission Access: Overseer")
        self.assertTrue(self.can_reach_region("Overseer"))
        self.assertBeatable(True)
