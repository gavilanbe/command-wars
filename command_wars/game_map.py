"""GameMap and Tile classes."""

from .constants import P1, P2, NEUTRAL, CAPTURE_HP
from .terrain import TERRAINS


# Map character -> (terrain_key, owner)
MAP_CHARS = {
    ".": ("plain",    NEUTRAL),
    "♣": ("forest", NEUTRAL),   # ♣
    "^": ("mountain", NEUTRAL),
    "=": ("road",     NEUTRAL),
    "~": ("river",    NEUTRAL),
    "s": ("sea",      NEUTRAL),
    "c": ("city",     NEUTRAL),
    "f": ("factory",  NEUTRAL),
    "1": ("hq",       P1),
    "2": ("hq",       P2),
    "C": ("city",     P1),
    "D": ("city",     P2),
    "F": ("factory",  P1),
    "G": ("factory",  P2),
}


class Tile:
    __slots__ = ("terrain_key", "owner", "capture_hp")

    def __init__(self, terrain_key, owner):
        self.terrain_key = terrain_key
        self.owner = owner
        self.capture_hp = CAPTURE_HP

    @property
    def terrain(self):
        return TERRAINS[self.terrain_key]

    @property
    def building(self):
        return self.terrain.building

    @property
    def capturable(self):
        return self.terrain.capturable


class GameMap:
    def __init__(self, name, rows):
        self.name = name
        self.h = len(rows)
        self.w = max(len(r) for r in rows) if rows else 0
        self.tiles = []
        self.starting_positions = {P1: None, P2: None}

        for y, row in enumerate(rows):
            tile_row = []
            for x, ch in enumerate(row):
                terrain_key, owner = MAP_CHARS.get(ch, ("plain", NEUTRAL))
                tile = Tile(terrain_key, owner)
                if terrain_key == "hq" and owner in (P1, P2):
                    self.starting_positions[owner] = (x, y)
                tile_row.append(tile)
            while len(tile_row) < self.w:
                tile_row.append(Tile("plain", NEUTRAL))
            self.tiles.append(tile_row)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.tiles[y][x]
        return None

    def in_bounds(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h
