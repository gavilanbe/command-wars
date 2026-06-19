"""Unit types and Unit instances."""

from .constants import MAX_HP


class UnitType:
    __slots__ = ("key", "name", "cost", "movement", "move_type", "vision",
                 "min_range", "max_range", "indirect", "can_capture")

    def __init__(self, key, name, cost, movement, move_type, vision,
                 min_range=1, max_range=1, indirect=False, can_capture=False):
        self.key = key
        self.name = name
        self.cost = cost
        self.movement = movement
        self.move_type = move_type  # "foot", "wheels", "treads"
        self.vision = vision
        self.min_range = min_range
        self.max_range = max_range
        self.indirect = indirect
        self.can_capture = can_capture


UNIT_TYPES = {
    "infantry":  UnitType("infantry",  "Infantry",  1000, 3, "foot",   2,
                          can_capture=True),
    "mech":      UnitType("mech",      "Mech",      3000, 2, "foot",   2,
                          can_capture=True),
    "recon":     UnitType("recon",     "Recon",     4000, 8, "wheels", 5),
    "tank":      UnitType("tank",      "Tank",      7000, 6, "treads", 3),
    "artillery": UnitType("artillery", "Artillery", 6000, 5, "treads", 1,
                          min_range=2, max_range=3, indirect=True),
}

UNIT_ORDER = ["infantry", "mech", "recon", "tank", "artillery"]


class Unit:
    """An instance of a unit on the map."""

    def __init__(self, type_key, owner, x, y):
        self.type_key = type_key
        self.type = UNIT_TYPES[type_key]
        self.owner = owner   # player index (0 or 1)
        self.x = x
        self.y = y
        self.hp = MAX_HP
        self.moved = False
        self.capturing = 0           # capture progress
        self.capture_target = None   # (x, y) of building being captured

    @property
    def name(self):
        return self.type.name

    @property
    def alive(self):
        return self.hp > 0

    def reset_for_turn(self):
        self.moved = False
