from typing import TYPE_CHECKING

from rule_builder.rules import And, Has, Or, Rule, True_

from .constants import EVENT_TO_LOCATION_ID, Connections, Events
from .data import ITEMS_BY_KEY, RULES

if TYPE_CHECKING:
    from .world import DishonoredWorld


def term_to_rule(world: "DishonoredWorld", term: str) -> Rule:
    """Translate one contract term, such as 'power:Blink:2', into a rule"""
    parts = term.split(":")
    term_type = parts[0]

    # non-randomized requirements
    if term_type in ("key", "story", "coins"):
        return True_()

    if term_type != "power":
        raise ValueError(f"Unhandled rule term: {term}")

    # runes mode, treated as always met for now
    if world.options.power_unlocks.current_key != "items":
        return True_()

    # powers as items mode
    name = parts[1]
    count = int(parts[2]) if len(parts) > 2 else 1
    if name == "Blink" and not world.options.randomize_blink:
        count -= 1  # Blink I is given for free
    item = ITEMS_BY_KEY[f"power_{name}"]
    return Has(item.name, count)


def requirement_to_rule(world: "DishonoredWorld", requirement: str | dict) -> Rule:
    if isinstance(requirement, str):
        return term_to_rule(world, requirement)
    if "any_of" in requirement:
        return Or(*(requirement_to_rule(world, req) for req in requirement["any_of"]))
    if "all_of" in requirement:
        return And(*(requirement_to_rule(world, req) for req in requirement["all_of"]))
    raise ValueError(f"Invalid requirement: {requirement}")


def set_location_rules(world: "DishonoredWorld") -> None:
    for location in world.get_locations():
        location_id = location.address
        if location_id is None:
            continue
        location_requirements = RULES[location_id]
        location_rules = And(*(requirement_to_rule(world, req) for req in location_requirements))
        world.set_rule(location, location_rules)
    for event, location_id in EVENT_TO_LOCATION_ID.items():
        location_requirements = RULES[location_id]
        location_rules = And(*(requirement_to_rule(world, req) for req in location_requirements))
        location = world.get_location(event)
        world.set_rule(location, location_rules)


def set_connection_rules(world: "DishonoredWorld") -> None:
    mission_gating = world.options.mission_gating.current_key == "missions"
    for connection in Connections:
        rule: Rule
        entrance = world.get_entrance(connection)
        match connection:
            case Connections.PRISON_TO_OVERSEER:
                rule = Has(Events.PRISON_COMPLETED)
                if mission_gating:
                    rule = rule & Has(ITEMS_BY_KEY["mission_1"].name)
            case _:
                continue
        world.set_rule(entrance, rule)


def set_rules(world: "DishonoredWorld") -> None:
    set_location_rules(world)
    set_connection_rules(world)
    world.set_completion_rule(Has(Events.OVERSEER_COMPLETED))
