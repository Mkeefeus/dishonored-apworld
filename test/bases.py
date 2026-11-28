from test.bases import WorldTestBase

from ..world import DishonoredWorld


class DishonoredTestBase(WorldTestBase):
    """Base class for the Dishonored tests.

    A subclass sets ``options`` to choose the seed's settings. Options left out use their defaults.
    Subclasses with options also run Archipelago's standard tests: everything is reachable with all items,
    something is reachable with no items, and the world fills.
    """

    game = "Dishonored"
    world: DishonoredWorld

    def pool_count(self, item_name: str) -> int:
        """How many copies of an item are in the item pool"""
        return len(self.get_items_by_name(item_name))

    def sweep(self) -> None:
        """Collect every event that is reachable with what the test state holds"""
        self.multiworld.state.sweep_for_advancements()
