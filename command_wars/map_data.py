"""Predefined maps.

Map symbols:
    .  plain        ♣  forest      ^  mountain
    =  road         ~  river       s  sea
    c  neutral city f  neutral factory
    1  P1 HQ        2  P2 HQ
    C  P1 city      D  P2 city
    F  P1 factory   G  P2 factory

All maps are exactly 15 tiles wide and 10 tiles tall so they fit on an 80x24
terminal (15 * TILE_W + sidebar = 45 + 33 = 78 cols).
"""

from .game_map import GameMap


def _check(rows, w=15, h=10):
    assert len(rows) == h, f"expected {h} rows, got {len(rows)}"
    for i, r in enumerate(rows):
        assert len(r) == w, f"row {i} has {len(r)} chars (want {w}): {r!r}"
    return rows


MAPS = {
    "battleground": GameMap("Battleground", _check([
        "1Fc...^.....c2.",
        "FC...♣♣......G.",
        "...===========.",
        "...=.........=.",
        "♣♣.=...c.....=.",
        "...=.........=.",
        "♣..=.....c...=.",
        "...===========.",
        "..f...♣♣...c..f",
        ".c.....^.......",
    ])),

    "twin_peaks": GameMap("Twin Peaks", _check([
        "1Fc.♣......♣..2",
        "C............cG",
        ".cf.........fc.",
        "...===========.",
        "♣♣.=..^.^..=.♣♣",
        "...=...c...=...",
        "♣♣.=.^...^.=.♣♣",
        "...===========.",
        ".cf.........fc.",
        "C.............D",
    ])),

    "skirmish": GameMap("Quick Skirmish", _check([
        "1Fc.........cG2",
        ".C............D",
        "...♣♣......♣♣..",
        "...=========...",
        "♣..=...c...=..♣",
        "♣..=.......=..♣",
        "...=========...",
        "...♣♣......♣♣..",
        ".C..^......^..D",
        "f.c.........c.f",
    ])),
}

MAP_ORDER = ["battleground", "twin_peaks", "skirmish"]
