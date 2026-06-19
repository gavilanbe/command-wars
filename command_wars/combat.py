"""Combat: damage calculations and attack resolution."""

from .terrain import TERRAINS


# Base damage matrix: attacker_key -> defender_key -> base damage (0-100+)
# Loosely modelled after Advance Wars 1.
DAMAGE_TABLE = {
    "infantry": {
        "infantry": 55, "mech": 45, "recon": 12, "tank": 5, "artillery": 15,
    },
    "mech": {
        "infantry": 65, "mech": 55, "recon": 85, "tank": 55, "artillery": 70,
    },
    "recon": {
        "infantry": 70, "mech": 65, "recon": 35, "tank": 6, "artillery": 45,
    },
    "tank": {
        "infantry": 75, "mech": 70, "recon": 85, "tank": 55, "artillery": 70,
    },
    "artillery": {
        "infantry": 90, "mech": 85, "recon": 80, "tank": 70, "artillery": 75,
    },
}


def can_attack(attacker, defender):
    """True if attacker can deal any damage to defender (unit-type matchup)."""
    return DAMAGE_TABLE.get(attacker.type_key, {}).get(defender.type_key, 0) > 0


def calc_damage(attacker, defender, defender_terrain_key):
    """Return damage (0-10 HP) dealt by attacker to defender on given terrain."""
    base = DAMAGE_TABLE.get(attacker.type_key, {}).get(defender.type_key, 0)
    if base <= 0:
        return 0
    atk_factor = attacker.hp / 10.0
    terrain = TERRAINS.get(defender_terrain_key)
    def_stars = terrain.defense if terrain else 0
    def_factor = 1.0 - (def_stars * 0.1 * defender.hp / 10.0)
    if def_factor < 0:
        def_factor = 0
    raw = base * atk_factor * def_factor / 10.0
    dmg = int(round(raw))
    if dmg < 1 and base > 0 and attacker.hp >= 3:
        dmg = 1
    return max(0, min(10, dmg))


def in_range(attacker, target_x, target_y, from_x=None, from_y=None):
    """True if target tile is in attacker's range from given position."""
    fx = attacker.x if from_x is None else from_x
    fy = attacker.y if from_y is None else from_y
    dist = abs(fx - target_x) + abs(fy - target_y)
    return attacker.type.min_range <= dist <= attacker.type.max_range


def perform_attack(attacker, defender, attacker_terrain_key, defender_terrain_key):
    """Resolve attack. Attacker hits first; defender counters if alive & able.

    Returns dict with damage dealt and kill flags.
    """
    dmg_to_def = calc_damage(attacker, defender, defender_terrain_key)
    defender.hp = max(0, defender.hp - dmg_to_def)

    dmg_to_atk = 0
    if defender.hp > 0 and not attacker.type.indirect:
        # Defender counters only if also a direct attacker, adjacent
        if not defender.type.indirect and defender.type.max_range == 1:
            dist = abs(attacker.x - defender.x) + abs(attacker.y - defender.y)
            if dist == 1:
                dmg_to_atk = calc_damage(defender, attacker, attacker_terrain_key)
                attacker.hp = max(0, attacker.hp - dmg_to_atk)

    return {
        "dmg_to_def": dmg_to_def,
        "dmg_to_atk": dmg_to_atk,
        "defender_killed": defender.hp == 0,
        "attacker_killed": attacker.hp == 0,
    }
