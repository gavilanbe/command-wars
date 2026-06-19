"""Simple AI player.

The AI follows a heuristic loop each turn:
  1. For each of its units (in random order), pick the best move/attack/capture.
  2. After moving all units, try to build new units at owned factories.
  3. End turn.
"""

import random

from .combat import DAMAGE_TABLE, calc_damage, can_attack, in_range
from .pathfinding import compute_reachable, compute_attack_tiles_from
from .units import UNIT_TYPES


def _occupant(units, x, y):
    for u in units:
        if u.alive and u.x == x and u.y == y:
            return u
    return None


def _manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _enemy_hq_pos(state, owner):
    for y in range(state.map.h):
        for x in range(state.map.w):
            t = state.map.get(x, y)
            if t.terrain_key == "hq" and t.owner not in (owner, -1):
                return (x, y)
    return None


def _capture_targets(state, owner):
    """Capturable buildings (neutral or enemy-owned)."""
    targets = []
    for y in range(state.map.h):
        for x in range(state.map.w):
            t = state.map.get(x, y)
            if t.capturable and t.owner != owner:
                targets.append((x, y))
    return targets


class AIPlayer:
    def __init__(self, player_idx):
        self.idx = player_idx

    def take_turn(self, state, stdscr, renderer):
        # Move/attack with each unit
        my_units = [u for u in state.units if u.alive and u.owner == self.idx]
        random.shuffle(my_units)
        for unit in my_units:
            if not unit.alive or unit.moved:
                continue
            self._act_unit(state, unit, stdscr, renderer)

        # Build units at factories
        self._build_units(state)

        # End turn
        state.end_turn()

    # ----- per-unit decision -----

    def _act_unit(self, state, unit, stdscr, renderer):
        reachable = compute_reachable(unit, state.map, state.units)

        # 1) Try to attack the best enemy in range from some reachable tile.
        best_attack = self._find_best_attack(state, unit, reachable)
        if best_attack is not None:
            move_to, target_pos, score = best_attack
            self._do_move(state, unit, move_to)
            self._do_attack(state, unit, target_pos)
            self._render_pause(state, stdscr, renderer)
            unit.moved = True
            return

        # 2) Infantry/mech: pursue capture targets.
        if unit.type.can_capture:
            cap_target = self._closest_capture(state, unit, reachable)
            if cap_target is not None:
                self._do_move(state, unit, cap_target)
                if cap_target in [(tx, ty) for tx, ty in _capture_targets(state, self.idx)]:
                    self._do_capture(state, unit, cap_target)
                self._render_pause(state, stdscr, renderer)
                unit.moved = True
                return

        # 3) Move toward nearest enemy / enemy HQ.
        target = self._closest_enemy_or_hq(state, unit)
        if target is not None:
            move_to = self._best_step_toward(unit, reachable, target)
            self._do_move(state, unit, move_to)
            self._render_pause(state, stdscr, renderer)
            unit.moved = True
            return

        unit.moved = True

    # ----- helpers -----

    def _find_best_attack(self, state, unit, reachable):
        """Pick the (destination, target, score) that maximises damage dealt
        minus damage taken in retaliation. Indirect units only fire from start."""
        best = None
        best_score = -10_000

        destinations = [(unit.x, unit.y)] if unit.type.indirect else list(reachable)
        if unit.type.indirect and unit.moved:
            return None

        for mx, my in destinations:
            # Friendly occupant check (not for start tile)
            if (mx, my) != (unit.x, unit.y):
                occ = _occupant(state.units, mx, my)
                if occ is not None:
                    continue
            atk_tiles = compute_attack_tiles_from(unit, mx, my, state.map)
            for tx, ty in atk_tiles:
                target = _occupant(state.units, tx, ty)
                if target is None or target.owner == self.idx:
                    continue
                if not can_attack(unit, target):
                    continue
                atk_terrain = state.map.get(mx, my).terrain_key
                def_terrain = state.map.get(tx, ty).terrain_key
                # Temporarily compute as if unit at (mx, my)
                orig_x, orig_y = unit.x, unit.y
                unit.x, unit.y = mx, my
                dmg = calc_damage(unit, target, def_terrain)
                # Counter-damage estimate
                counter = 0
                if (not unit.type.indirect and not target.type.indirect
                        and target.type.max_range == 1
                        and abs(mx - tx) + abs(my - ty) == 1
                        and target.hp - dmg > 0):
                    counter = calc_damage(target, unit, atk_terrain)
                unit.x, unit.y = orig_x, orig_y

                score = dmg * 100 - counter * 80
                # Favor killing blow
                if dmg >= target.hp:
                    score += 500
                # Slight bonus for hitting low-HP targets
                score += (10 - target.hp) * 2
                if score > best_score:
                    best_score = score
                    best = ((mx, my), (tx, ty), score)
        return best

    def _closest_capture(self, state, unit, reachable):
        """Among reachable tiles that are capturable buildings, pick the
        nearest enemy/neutral one. Otherwise the move closest to one."""
        cap_set = set(_capture_targets(state, self.idx))
        in_reach = [pos for pos in reachable if pos in cap_set]
        if in_reach:
            # already at HQ? prioritize HQ then factory then city
            def priority(pos):
                t = state.map.get(pos[0], pos[1])
                base = {"hq": 0, "factory": 1, "city": 2}.get(t.terrain_key, 3)
                return (base, _manhattan(pos, (unit.x, unit.y)))
            in_reach.sort(key=priority)
            return in_reach[0]
        # else move toward closest capture target
        if not cap_set:
            return None
        target = min(cap_set, key=lambda p: _manhattan(p, (unit.x, unit.y)))
        return self._best_step_toward(unit, reachable, target)

    def _closest_enemy_or_hq(self, state, unit):
        enemies = [u for u in state.units if u.alive and u.owner != self.idx]
        targets = [(u.x, u.y) for u in enemies]
        hq = _enemy_hq_pos(state, self.idx)
        if hq:
            targets.append(hq)
        if not targets:
            return None
        return min(targets, key=lambda p: _manhattan(p, (unit.x, unit.y)))

    def _best_step_toward(self, unit, reachable, target):
        if not reachable:
            return (unit.x, unit.y)
        return min(reachable, key=lambda p: (_manhattan(p, target), -p[0], -p[1]))

    def _do_move(self, state, unit, dest):
        unit.x, unit.y = dest
        # Reset capture if moved off
        if unit.capturing > 0 and unit.capture_target != dest:
            unit.capturing = 0
            unit.capture_target = None

    def _do_attack(self, state, unit, target_pos):
        from .combat import perform_attack
        target = _occupant(state.units, *target_pos)
        if target is None:
            return
        atk_terrain = state.map.get(unit.x, unit.y).terrain_key
        def_terrain = state.map.get(target_pos[0], target_pos[1]).terrain_key
        result = perform_attack(unit, target, atk_terrain, def_terrain)
        msg = f"AI {unit.name} -> {target.name}: -{result['dmg_to_def']}"
        if result["dmg_to_atk"] > 0:
            msg += f" (counter -{result['dmg_to_atk']})"
        if result["defender_killed"]:
            msg += " KO"
        state.message = msg
        state.remove_dead_units()
        state.check_win()

    def _do_capture(self, state, unit, pos):
        tile = state.map.get(*pos)
        if not tile.capturable or tile.owner == self.idx:
            return
        unit.capturing += unit.hp
        unit.capture_target = pos
        if unit.capturing >= 20:
            tile.owner = self.idx
            unit.capturing = 0
            unit.capture_target = None
            state.message = f"AI captured a {tile.terrain.name}!"
            state.check_win()

    def _build_units(self, state):
        player = state.players[self.idx]
        for y in range(state.map.h):
            for x in range(state.map.w):
                t = state.map.get(x, y)
                if t.terrain_key != "factory" or t.owner != self.idx:
                    continue
                if _occupant(state.units, x, y) is not None:
                    continue
                # Choose unit to build (prefer Tank, then Artillery, then Infantry)
                preference = ["tank", "artillery", "recon", "mech", "infantry"]
                # Force some infantry to capture if AI has few capturers
                capturers = sum(1 for u in state.units
                                if u.alive and u.owner == self.idx and u.type.can_capture)
                if capturers < 2:
                    preference = ["infantry"] + preference
                for key in preference:
                    cost = UNIT_TYPES[key].cost
                    if player.funds >= cost:
                        player.funds -= cost
                        state.add_unit(key, self.idx, x, y).moved = True
                        break

    def _render_pause(self, state, stdscr, renderer):
        """Brief render so player can follow the AI's actions."""
        import curses
        renderer.draw_all(state)
        stdscr.refresh()
        # short delay
        curses.napms(220)
