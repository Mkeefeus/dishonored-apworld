# ruff: noqa: RUF012
import json
import pkgutil
from importlib.util import find_spec
from unittest import skipUnless

from .bases import DishonoredTestBase


def load_schema() -> dict:
    # __package__ is this test folder. The schema sits in the world folder above it.
    world_package = __package__.rsplit(".", 1)[0]
    raw = pkgutil.get_data(world_package, "contract/slot_data.schema.json")
    assert raw is not None, "slot_data.schema.json is missing"
    return json.loads(raw)


class SlotDataChecks:
    """Checks shared by every settings combination below. Not a test case on its own."""

    def sent_data(self: DishonoredTestBase) -> dict:
        # Round trip through JSON, so the test sees what the mod will receive
        return json.loads(json.dumps(self.world.fill_slot_data()))

    def test_keys_match_schema(self: DishonoredTestBase) -> None:
        schema = load_schema()
        data = SlotDataChecks.sent_data(self)
        self.assertEqual(set(data), set(schema["required"]))
        self.assertEqual(set(data["options"]), set(schema["properties"]["options"]["required"]))

    @skipUnless(find_spec("jsonschema"), "jsonschema is not installed")
    def test_validates_against_schema(self: DishonoredTestBase) -> None:
        import jsonschema

        jsonschema.Draft202012Validator(load_schema()).validate(SlotDataChecks.sent_data(self))


class TestDefaultSlotData(SlotDataChecks, DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "mission_gating": "none",
    }

    def test_values(self) -> None:
        options = self.sent_data()["options"]
        self.assertEqual(options["power_unlocks"], "items")
        self.assertEqual(options["mission_gating"], "none")
        self.assertEqual(options["goal"], "rescue_emily")
        for name in ("randomize_blink", "randomize_heart", "death_link"):
            with self.subTest(name):
                self.assertIs(options[name], False)


class TestChangedSlotData(SlotDataChecks, DishonoredTestBase):
    options = {
        "power_unlocks": "items",
        "randomize_blink": True,
        "randomize_heart": True,
        "mission_gating": "missions",
        "death_link": True,
        "location_groups": ["runes", "charms", "ghost"],
    }

    def test_values(self) -> None:
        options = self.sent_data()["options"]
        self.assertEqual(options["mission_gating"], "missions")
        for name in ("randomize_blink", "randomize_heart", "death_link"):
            with self.subTest(name):
                self.assertIs(options[name], True)

    def test_location_groups_include_mission_completion(self) -> None:
        groups = self.sent_data()["options"]["location_groups"]
        self.assertEqual(groups, ["charms", "ghost", "mission_completion", "runes"])


class TestRunesModeSlotData(SlotDataChecks, DishonoredTestBase):
    options = {
        "power_unlocks": "runes",
        "randomize_blink": True,
    }

    def test_randomized_blink_is_reported_off(self) -> None:
        options = self.sent_data()["options"]
        self.assertEqual(options["power_unlocks"], "runes")
        self.assertIs(options["randomize_blink"], False)
