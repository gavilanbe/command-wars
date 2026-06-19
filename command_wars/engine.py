"""Main game engine: state, input handling and the top-level loop."""

import curses

from .ai import AIPlayer
from .combat import can_attack, perform_attack
from .constants import (
    P1, P2, CAPTURE_HP, CITY_INCOME, MIN_SCREEN_W, MIN_SCREEN_H,
)
from .map_data import MAPS
from .menu import map_select_menu, show_game_over, show_help, title_menu
from .pathfinding import (
    compute_attack_overlay,
    compute_attack_tiles_from,
    compute_reachable,
)
from .player import Player
from .renderer import Renderer, init_colors, safe_addstr
from .units import UNIT_TYPES, Unit


# ---------------------------------------------------------------------------
# Game state
# ---------------------------------------------------------------------------


class GameState:
    def __init__(self, game_map, players):
        self.map = game_map
        self.players = players
        self.units = []
        self.current_player_idx = 0
        self.turn_count = 1
        self.cursor = [0, 0]
        self.selected_unit = None
        self.reachable_tiles = set()
        self.attack_tiles = set()
        self.message = ""
        self.game_over = False
        self.winner = None

        # Mode is one of: view, unit_selected, action_menu, targeting, build_menu
        self.mode = "view"
        self.action_menu = []
        self.menu_idx = 0
        self.pending_move = None
        self.target_list = []
        self.build_units = []

    @property
    def current_player(self):
        return self.players[self.current_player_idx]

    def add_unit(self, type_key, owner_idx, x, y):
        u = Unit(type_key, owner_idx, x, y)
        self.units.append(u)
        return u

    def unit_at(self, x, y, alive_only=True):
        for u in self.units:
            if u.x == x and u.y == y and (not alive_only or u.alive):
                return u
        return None

    def remove_dead_units(self):
        self.units = [u for u in self.units if u.alive]

    def collect_income(self, player):
        income = 0
        for y in range(self.map.h):
            for x in range(self.map.w):
                t = self.map.get(x, y)
                if t.building and t.owner == player.idx:
                    income += CITY_INCOME
        player.funds += income
        return income

    def end_turn(self):
        self.selected_unit = None
        self.reachable_tiles = set()
        self.attack_tiles = set()
        self.mode = "view"
        self.action_menu = []
        self.pending_move = None
        self.target_list = []

        self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
        if self.current_player_idx == 0:
            self.turn_count += 1

        for u in self.units:
            if u.owner == self.current_player_idx:
                u.reset_for_turn()

        income = self.collect_income(self.current_player)
        self.message = f"{self.current_player.name}'s turn. +£{income}"
        self.check_win()

    def check_win(self):
        for p in self.players:
            others = [op for op in self.players if op.idx != p.idx]
            for op in others:
                has_hq = False
                has_factory = False
                for y in range(self.map.h):
                    for x in range(self.map.w):
                        t = self.map.get(x, y)
                        if t.owner == op.idx:
                            if t.terrain_key == "hq":
                                has_hq = True
                            elif t.terrain_key == "factory":
                                has_factory = True
                if not has_hq:
                    self.game_over = True
                    self.winner = p
                    return
                has_units = any(u.owner == op.idx and u.alive for u in self.units)
                if not has_units and not has_factory:
                    self.game_over = True
                    self.winner = p
                    return


# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------


def init_game(map_key):
    game_map = MAPS[map_key]
    p1 = Player(0, "Red Army", is_human=True)
    p2 = Player(1, "Blue Army", is_human=False)
    state = GameState(game_map, [p1, p2])

    # Place a starting infantry adjacent to each HQ (or on the HQ itself).
    for player in (p1, p2):
        hq = game_map.starting_positions.get(player.idx)
        if hq is None:
            continue
        x, y = hq
        spawn = None
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nx, ny = x + dx, y + dy
            if not game_map.in_bounds(nx, ny):
                continue
            t = game_map.get(nx, ny)
            if t.terrain.move_costs.get("foot"):
                spawn = (nx, ny)
                break
        if spawn is None:
            spawn = (x, y)
        state.add_unit("infantry", player.idx, *spawn)

    # Cursor on player 1 HQ
    if game_map.starting_positions.get(P1):
        state.cursor = list(game_map.starting_positions[P1])
    state.collect_income(state.current_player)
    state.message = f"{state.current_player.name}'s turn. Press E to end."
    return state


# ---------------------------------------------------------------------------
# Input handlers (one per mode)
# ---------------------------------------------------------------------------


def _move_cursor(state, key):
    if key in (curses.KEY_LEFT, ord("h")):
        state.cursor[0] = max(0, state.cursor[0] - 1)
    elif key in (curses.KEY_RIGHT, ord("l")):
        state.cursor[0] = min(state.map.w - 1, state.cursor[0] + 1)
    elif key in (curses.KEY_UP, ord("k")):
        state.cursor[1] = max(0, state.cursor[1] - 1)
    elif key in (curses.KEY_DOWN, ord("j")):
        state.cursor[1] = min(state.map.h - 1, state.cursor[1] + 1)


def handle_view_input(key, state):
    _move_cursor(state, key)
    if key in (10, 13, curses.KEY_ENTER, ord(" ")):
        cx, cy = state.cursor
        u = state.unit_at(cx, cy)
        if u and u.owner == state.current_player_idx and not u.moved:
            state.selected_unit = u
            state.reachable_tiles = compute_reachable(u, state.map, state.units)
            state.attack_tiles = compute_attack_overlay(
                u, state.map, state.units, state.reachable_tiles
            )
            state.mode = "unit_selected"
            state.message = f"Selected {u.name}. Pick destination."
        elif u is None:
            tile = state.map.get(cx, cy)
            if tile.terrain_key == "factory" and tile.owner == state.current_player_idx:
                # Open build menu
                affordable = [k for k, ut in UNIT_TYPES.items()
                              if ut.cost <= state.current_player.funds]
                if not affordable:
                    state.message = "Not enough funds to build any unit."
                else:
                    # Show all units so player sees prices; selection logic checks funds
                    state.build_units = list(UNIT_TYPES.keys())
                    state.mode = "build_menu"
                    state.menu_idx = 0
        else:
            state.message = f"{u.name} ({state.players[u.owner].name})"
    elif key in (ord("e"), ord("E")):
        state.end_turn()
    elif key in (ord("q"), ord("Q")):
        state.game_over = True
        state.winner = None


def handle_selected_input(key, state):
    _move_cursor(state, key)
    if key in (10, 13, curses.KEY_ENTER, ord(" ")):
        cx, cy = state.cursor
        u = state.selected_unit
        if (cx, cy) not in state.reachable_tiles:
            state.message = "Out of move range."
            return
        # Disallow ending on another friendly unit's tile
        other = state.unit_at(cx, cy)
        if other and other is not u:
            state.message = "Tile occupied."
            return
        state.pending_move = (cx, cy)
        state.action_menu, state.target_list = _build_action_menu(state, u, cx, cy)
        state.menu_idx = 0
        state.mode = "action_menu"
    elif key in (27, ord("q"), ord("Q")):
        state.selected_unit = None
        state.reachable_tiles = set()
        state.attack_tiles = set()
        state.mode = "view"
        state.message = ""


def _build_action_menu(state, unit, mx, my):
    actions = []
    targets = []
    # Attack possibilities
    if unit.type.indirect:
        # Indirect: only fire if didn't move (mx, my must equal current pos)
        if (mx, my) == (unit.x, unit.y):
            for tx, ty in compute_attack_tiles_from(unit, mx, my, state.map):
                t = state.unit_at(tx, ty)
                if t and t.owner != unit.owner and can_attack(unit, t):
                    targets.append((tx, ty))
    else:
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            tx, ty = mx + dx, my + dy
            t = state.unit_at(tx, ty)
            if t and t.owner != unit.owner and can_attack(unit, t):
                targets.append((tx, ty))
    if targets:
        actions.append("Attack")
    # Capture
    tile = state.map.get(mx, my)
    if unit.type.can_capture and tile.capturable and tile.owner != unit.owner:
        actions.append("Capture")
    actions.append("Wait")
    return actions, targets


def handle_action_menu_input(key, state):
    if key in (curses.KEY_UP, ord("k")):
        state.menu_idx = (state.menu_idx - 1) % len(state.action_menu)
    elif key in (curses.KEY_DOWN, ord("j")):
        state.menu_idx = (state.menu_idx + 1) % len(state.action_menu)
    elif key in (10, 13, curses.KEY_ENTER, ord(" ")):
        action = state.action_menu[state.menu_idx]
        execute_action(action, state)
    elif key in (27, ord("q"), ord("Q")):
        # Cancel move: return to unit_selected
        state.mode = "unit_selected"
        state.cursor = [state.selected_unit.x, state.selected_unit.y]
        state.action_menu = []
        state.pending_move = None


def execute_action(action, state):
    u = state.selected_unit
    mx, my = state.pending_move
    # Commit movement
    old_x, old_y = u.x, u.y
    u.x, u.y = mx, my
    if (mx, my) != (old_x, old_y) and u.capturing > 0 and u.capture_target != (mx, my):
        u.capturing = 0
        u.capture_target = None

    if action == "Wait":
        u.moved = True
        finish_unit_action(state)
    elif action == "Capture":
        tile = state.map.get(mx, my)
        u.capturing += u.hp
        u.capture_target = (mx, my)
        if u.capturing >= CAPTURE_HP:
            tile.owner = u.owner
            u.capturing = 0
            u.capture_target = None
            state.message = f"Captured {tile.terrain.name}!"
        else:
            state.message = f"Capturing... ({u.capturing}/{CAPTURE_HP})"
        u.moved = True
        finish_unit_action(state)
    elif action == "Attack":
        if len(state.target_list) == 1:
            execute_attack(state.target_list[0], state)
        else:
            state.mode = "targeting"
            state.menu_idx = 0
            state.cursor = list(state.target_list[0])


def finish_unit_action(state):
    state.selected_unit = None
    state.reachable_tiles = set()
    state.attack_tiles = set()
    state.pending_move = None
    state.action_menu = []
    state.mode = "view"
    state.remove_dead_units()
    state.check_win()


def execute_attack(target_pos, state):
    u = state.selected_unit
    tx, ty = target_pos
    target = state.unit_at(tx, ty)
    if target is None:
        state.message = "Target lost."
        finish_unit_action(state)
        return
    atk_terrain = state.map.get(u.x, u.y).terrain_key
    def_terrain = state.map.get(tx, ty).terrain_key
    result = perform_attack(u, target, atk_terrain, def_terrain)
    msg = f"{u.name} -> {target.name}: -{result['dmg_to_def']}"
    if result["dmg_to_atk"] > 0:
        msg += f" (counter -{result['dmg_to_atk']})"
    if result["defender_killed"]:
        msg += "  KO!"
    if result["attacker_killed"]:
        msg += "  (you fell!)"
    state.message = msg
    u.moved = True
    finish_unit_action(state)


def handle_targeting_input(key, state):
    if key in (curses.KEY_UP, curses.KEY_LEFT, ord("k"), ord("h")):
        state.menu_idx = (state.menu_idx - 1) % len(state.target_list)
        state.cursor = list(state.target_list[state.menu_idx])
    elif key in (curses.KEY_DOWN, curses.KEY_RIGHT, ord("j"), ord("l")):
        state.menu_idx = (state.menu_idx + 1) % len(state.target_list)
        state.cursor = list(state.target_list[state.menu_idx])
    elif key in (10, 13, curses.KEY_ENTER, ord(" ")):
        execute_attack(state.target_list[state.menu_idx], state)
    elif key in (27, ord("q"), ord("Q")):
        state.mode = "action_menu"


def handle_build_menu_input(key, state):
    if key in (curses.KEY_UP, ord("k")):
        state.menu_idx = (state.menu_idx - 1) % len(state.build_units)
    elif key in (curses.KEY_DOWN, ord("j")):
        state.menu_idx = (state.menu_idx + 1) % len(state.build_units)
    elif key in (10, 13, curses.KEY_ENTER, ord(" ")):
        key_chosen = state.build_units[state.menu_idx]
        ut = UNIT_TYPES[key_chosen]
        if state.current_player.funds < ut.cost:
            state.message = f"Not enough funds for {ut.name} (£{ut.cost})."
            return
        cx, cy = state.cursor
        state.current_player.funds -= ut.cost
        u = state.add_unit(key_chosen, state.current_player_idx, cx, cy)
        u.moved = True
        state.message = f"Built {ut.name} (-£{ut.cost})"
        state.mode = "view"
        state.build_units = []
    elif key in (27, ord("q"), ord("Q")):
        state.mode = "view"
        state.build_units = []


# ---------------------------------------------------------------------------
# Game loops
# ---------------------------------------------------------------------------


def main_loop(stdscr, renderer, state, ai):
    while not state.game_over:
        renderer.draw_all(state)
        stdscr.refresh()

        if state.current_player.is_human:
            key = stdscr.getch()
            if state.mode == "view":
                handle_view_input(key, state)
            elif state.mode == "unit_selected":
                handle_selected_input(key, state)
            elif state.mode == "action_menu":
                handle_action_menu_input(key, state)
            elif state.mode == "targeting":
                handle_targeting_input(key, state)
            elif state.mode == "build_menu":
                handle_build_menu_input(key, state)
        else:
            ai.take_turn(state, stdscr, renderer)


def check_terminal_size(stdscr):
    max_y, max_x = stdscr.getmaxyx()
    if max_y < MIN_SCREEN_H or max_x < MIN_SCREEN_W:
        stdscr.erase()
        msg = f"Terminal too small: need {MIN_SCREEN_W}x{MIN_SCREEN_H}, got {max_x}x{max_y}."
        safe_addstr(stdscr, 0, 0, msg)
        safe_addstr(stdscr, 1, 0, "Resize and try again. Press any key to quit.")
        stdscr.refresh()
        stdscr.getch()
        return False
    return True


def main():
    def run(stdscr):
        curses.curs_set(0)
        stdscr.keypad(True)
        init_colors()
        if not check_terminal_size(stdscr):
            return
        renderer = Renderer(stdscr)

        while True:
            choice = title_menu(stdscr, renderer)
            if choice == "quit":
                return
            if choice == "help":
                show_help(stdscr, renderer)
                continue
            if choice == "new_game":
                map_key = map_select_menu(stdscr, renderer)
                if map_key is None:
                    continue
                state = init_game(map_key)
                ai = AIPlayer(P2)
                main_loop(stdscr, renderer, state, ai)
                show_game_over(stdscr, renderer, state)

    curses.wrapper(run)
