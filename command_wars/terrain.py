"""Terrain types and their gameplay properties."""


class Terrain:
    __slots__ = ("name", "defense", "move_costs", "capturable", "building", "key")

    def __init__(self, key, name, defense, move_costs, capturable=False, building=False):
        self.key = key
        self.name = name
        self.defense = defense  # 0-4 (stars)
        # move_costs: dict of move_type -> cost in MP, or None for impassable
        self.move_costs = move_costs
        self.capturable = capturable
        self.building = building


TERRAINS = {
    "plain":    Terrain("plain",    "Plain",    1, {"foot": 1, "wheels": 1, "treads": 1}),
    "forest":   Terrain("forest",   "Forest",   2, {"foot": 1, "wheels": 3, "treads": 2}),
    "mountain": Terrain("mountain", "Mountain", 4, {"foot": 2, "wheels": None, "treads": None}),
    "road":     Terrain("road",     "Road",     0, {"foot": 1, "wheels": 1, "treads": 1}),
    "river":    Terrain("river",    "River",    0, {"foot": 2, "wheels": None, "treads": None}),
    "sea":      Terrain("sea",      "Sea",      0, {"foot": None, "wheels": None, "treads": None}),
    "city":     Terrain("city",     "City",     3, {"foot": 1, "wheels": 1, "treads": 1},
                        capturable=True, building=True),
    "hq":       Terrain("hq",       "HQ",       4, {"foot": 1, "wheels": 1, "treads": 1},
                        capturable=True, building=True),
    "factory":  Terrain("factory",  "Factory",  3, {"foot": 1, "wheels": 1, "treads": 1},
                        capturable=True, building=True),
}


def move_cost(terrain_key, move_type):
    """Return the MP cost to enter a tile of given terrain, or None if impassable."""
    t = TERRAINS.get(terrain_key)
    if t is None:
        return None
    return t.move_costs.get(move_type)
