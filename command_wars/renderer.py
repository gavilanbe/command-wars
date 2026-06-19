"""Curses-based renderer for Command Wars."""

import curses

from .assets import (
    TERRAIN_ART, UNIT_SYMBOLS, TITLE_LINES, SUBTITLE,
    VICTORY_BANNER, DEFEAT_BANNER,
)
from .constants import (
    TILE_W, TILE_H, MAP_AREA_W, MAP_AREA_H, SIDEBAR_X, SIDEBAR_W,
    MAX_HP, CAPTURE_HP,
    CP_DEFAULT, CP_PLAYER1, CP_PLAYER2, CP_NEUTRAL,
    CP_PLAINS, CP_FOREST, CP_MOUNTAIN, CP_ROAD, CP_RIVER, CP_SEA,
    CP_CURSOR, CP_MOVE_RANGE, CP_ATTACK_RANGE, CP_SELECTED, CP_FUNDS,
    CP_PLAYER1_UNIT, CP_PLAYER2_UNIT,
    CP_PLAYER1_BUILDING, CP_PLAYER2_BUILDING, CP_NEUTRAL_BUILDING,
    CP_HEADER, CP_HP_HIGH, CP_HP_LOW, CP_MENU, CP_MENU_SEL, CP_BORDER,
    CP_VICTORY, CP_DEFEAT,
)
from .units import UNIT_TYPES
from .terrain import TERRAINS


TERRAIN_FG = {
    "plain":    CP_PLAINS,
    "forest":   CP_FOREST,
    "mountain": CP_MOUNTAIN,
    "road":     CP_ROAD,
    "river":    CP_RIVER,
    "sea":      CP_SEA,
}

TERRAIN_ATTR = {
    "forest": curses.A_BOLD,
    "sea":    curses.A_BOLD,
}


def init_colors():
    """Initialize all color pairs. Falls back gracefully on 8-color terms."""
    curses.start_color()
    try:
        curses.use_default_colors()
        default_bg = -1
    except curses.error:
        default_bg = curses.COLOR_BLACK

    def pair(idx, fg, bg=default_bg):
        try:
            curses.init_pair(idx, fg, bg)
        except curses.error:
            pass

    pair(CP_DEFAULT, curses.COLOR_WHITE)
    pair(CP_PLAYER1, curses.COLOR_RED)
    pair(CP_PLAYER2, curses.COLOR_CYAN)
    pair(CP_NEUTRAL, curses.COLOR_WHITE)

    pair(CP_PLAINS,   curses.COLOR_GREEN)
    pair(CP_FOREST,   curses.COLOR_GREEN)
    pair(CP_MOUNTAIN, curses.COLOR_WHITE)
    pair(CP_ROAD,     curses.COLOR_YELLOW)
    pair(CP_RIVER,    curses.COLOR_CYAN)
    pair(CP_SEA,      curses.COLOR_BLUE)

    pair(CP_PLAYER1_BUILDING, curses.COLOR_RED)
    pair(CP_PLAYER2_BUILDING, curses.COLOR_CYAN)
    pair(CP_NEUTRAL_BUILDING, curses.COLOR_WHITE)

    pair(CP_PLAYER1_UNIT, curses.COLOR_WHITE, curses.COLOR_RED)
    pair(CP_PLAYER2_UNIT, curses.COLOR_WHITE, curses.COLOR_BLUE)

    pair(CP_CURSOR,        curses.COLOR_BLACK, curses.COLOR_YELLOW)
    pair(CP_MOVE_RANGE,    curses.COLOR_WHITE, curses.COLOR_BLUE)
    pair(CP_ATTACK_RANGE,  curses.COLOR_WHITE, curses.COLOR_MAGENTA)
    pair(CP_SELECTED,      curses.COLOR_BLACK, curses.COLOR_GREEN)
    pair(CP_FUNDS,         curses.COLOR_YELLOW)
    pair(CP_HEADER,        curses.COLOR_BLACK, curses.COLOR_WHITE)
    pair(CP_HP_HIGH,       curses.COLOR_GREEN)
    pair(CP_HP_LOW,        curses.COLOR_RED)
    pair(CP_MENU,          curses.COLOR_WHITE)
    pair(CP_MENU_SEL,      curses.COLOR_BLACK, curses.COLOR_YELLOW)
    pair(CP_BORDER,        curses.COLOR_WHITE)
    pair(CP_VICTORY,       curses.COLOR_YELLOW)
    pair(CP_DEFEAT,        curses.COLOR_RED)


def safe_addstr(stdscr, y, x, text, attr=0):
    """Add string without raising on overflow at bottom-right corner."""
    try:
        stdscr.addstr(y, x, text, attr)
    except curses.error:
        pass


class Renderer:
    """Renders the game state to a curses window."""

    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.map_origin = (1, 0)  # (y, x)

    # ---------- top-level ----------

    def draw_all(self, state):
        self.stdscr.erase()
        self.draw_header(state)
        self.draw_map(state)
        self.draw_sidebar(state)
        self.draw_footer(state)
        if state.mode == "action_menu":
            self.draw_action_menu(state)
        elif state.mode == "build_menu":
            self.draw_build_menu(state)

    # ---------- header / footer ----------

    def draw_header(self, state):
        max_y, max_x = self.stdscr.getmaxyx()
        player_color = CP_PLAYER1 if state.current_player_idx == 0 else CP_PLAYER2
        bar = " ▓▒░ COMMAND WARS ░▒▓ ║ "
        bar += f"DAY {state.turn_count:02d} ║ "
        bar += f"{state.current_player.name.upper()} ║ "
        bar += f"£{state.current_player.funds}"
        bar = bar.ljust(max_x)[:max_x]
        attr = curses.color_pair(CP_HEADER) | curses.A_BOLD
        safe_addstr(self.stdscr, 0, 0, bar, attr)
        # Player tag accent
        tag = f" ◄ {state.current_player.name.upper()} ► "
        safe_addstr(self.stdscr, 0, max_x - len(tag) - 1, tag,
                    curses.color_pair(player_color) | curses.A_BOLD | curses.A_REVERSE)

    def draw_footer(self, state):
        max_y, max_x = self.stdscr.getmaxyx()
        y = MAP_AREA_H + 2
        if y >= max_y:
            return
        controls = {
            "view":           "Arrows: move  Enter: select  E: end turn  Q: quit",
            "unit_selected":  "Arrows: target  Enter: move here  Esc/Q: cancel",
            "action_menu":    "Up/Down: choose  Enter: confirm  Esc/Q: back",
            "targeting":      "Arrows: switch target  Enter: attack  Esc/Q: back",
            "build_menu":     "Up/Down: choose unit  Enter: build  Esc/Q: cancel",
        }.get(state.mode, "")
        safe_addstr(self.stdscr, y, 0, controls.ljust(max_x)[:max_x],
                    curses.color_pair(CP_MENU))
        # Message line below controls
        if y + 1 < max_y and state.message:
            msg = (" " + state.message).ljust(max_x)[:max_x]
            attr = curses.color_pair(CP_FUNDS) | curses.A_BOLD
            safe_addstr(self.stdscr, y + 1, 0, msg, attr)

    # ---------- map ----------

    def draw_map(self, state):
        for y in range(state.map.h):
            for x in range(state.map.w):
                self.draw_tile(state, x, y)

    def draw_tile(self, state, x, y):
        oy, ox = self.map_origin
        sx = ox + x * TILE_W
        sy = oy + y * TILE_H
        tile = state.map.get(x, y)
        unit = state.unit_at(x, y)

        top, bot = TERRAIN_ART[tile.terrain_key]

        # Color & attributes for terrain
        if tile.building:
            if tile.owner == 0:
                color = CP_PLAYER1_BUILDING
            elif tile.owner == 1:
                color = CP_PLAYER2_BUILDING
            else:
                color = CP_NEUTRAL_BUILDING
            t_attr = curses.color_pair(color) | curses.A_BOLD
        else:
            color = TERRAIN_FG.get(tile.terrain_key, CP_DEFAULT)
            t_attr = curses.color_pair(color) | TERRAIN_ATTR.get(tile.terrain_key, 0)

        # Overlay shading for unit-selected mode
        overlay_char = None
        if state.mode in ("unit_selected", "action_menu") and state.selected_unit:
            if (x, y) in state.reachable_tiles:
                overlay_char = "move"
            elif (x, y) in state.attack_tiles:
                overlay_char = "attack"

        if overlay_char == "move":
            t_attr |= curses.A_REVERSE
        elif overlay_char == "attack":
            t_attr = (curses.color_pair(CP_ATTACK_RANGE) | curses.A_BOLD)

        safe_addstr(self.stdscr, sy, sx, top, t_attr)
        safe_addstr(self.stdscr, sy + 1, sx, bot, t_attr)

        # Unit on top
        if unit:
            sym = UNIT_SYMBOLS.get(unit.type_key, "?")
            unit_color = CP_PLAYER1_UNIT if unit.owner == 0 else CP_PLAYER2_UNIT
            unit_attr = curses.color_pair(unit_color) | curses.A_BOLD
            if unit.moved:
                unit_attr = curses.color_pair(unit_color) | curses.A_DIM
            unit_str = f"[{sym}]"
            safe_addstr(self.stdscr, sy, sx, unit_str, unit_attr)
            # HP indicator on bottom row when damaged
            if unit.hp < MAX_HP:
                hp_color = CP_HP_LOW if unit.hp <= 4 else CP_HP_HIGH
                hp_str = f" {unit.hp} "
                safe_addstr(self.stdscr, sy + 1, sx, hp_str,
                            curses.color_pair(hp_color) | curses.A_BOLD)
            # Capturing indicator
            if unit.capturing > 0:
                safe_addstr(self.stdscr, sy + 1, sx + TILE_W - 1, "⚑",
                            curses.color_pair(CP_FUNDS) | curses.A_BOLD)

        # Cursor highlight — heavy brackets so it pops over half-block tiles.
        if state.cursor[0] == x and state.cursor[1] == y:
            cursor_attr = curses.color_pair(CP_CURSOR) | curses.A_BOLD
            safe_addstr(self.stdscr, sy, sx, "┏", cursor_attr)
            safe_addstr(self.stdscr, sy, sx + TILE_W - 1, "┓", cursor_attr)
            safe_addstr(self.stdscr, sy + 1, sx, "┗", cursor_attr)
            safe_addstr(self.stdscr, sy + 1, sx + TILE_W - 1, "┛", cursor_attr)

    # ---------- sidebar ----------

    def draw_sidebar(self, state):
        x0 = SIDEBAR_X
        # Box border lives in the same vertical band as the map (rows 1..H).
        self._draw_box(1, x0 - 1, MAP_AREA_H, SIDEBAR_W + 1)

        y = 2
        cx, cy = state.cursor
        tile = state.map.get(cx, cy)
        unit = state.unit_at(cx, cy)

        # Cursor coords
        safe_addstr(self.stdscr, y, x0, f" ▸ CURSOR ({cx:2d},{cy:2d})".ljust(SIDEBAR_W),
                    curses.color_pair(CP_MENU) | curses.A_DIM)
        y += 1
        self._section_header(y, x0, " TERRAIN ")
        y += 1
        safe_addstr(self.stdscr, y, x0,
                    f" {tile.terrain.name}".ljust(SIDEBAR_W),
                    curses.color_pair(CP_MENU) | curses.A_BOLD)
        y += 1
        stars = "★" * tile.terrain.defense + "☆" * (4 - tile.terrain.defense)
        safe_addstr(self.stdscr, y, x0, f" Defense  {stars}".ljust(SIDEBAR_W),
                    curses.color_pair(CP_FUNDS))
        y += 1
        if tile.building and tile.capturable:
            owner_name = "Neutral"
            owner_color = CP_NEUTRAL
            if tile.owner == 0:
                owner_name = state.players[0].name
                owner_color = CP_PLAYER1
            elif tile.owner == 1:
                owner_name = state.players[1].name
                owner_color = CP_PLAYER2
            safe_addstr(self.stdscr, y, x0, f" Owner    {owner_name}".ljust(SIDEBAR_W),
                        curses.color_pair(owner_color) | curses.A_BOLD)
            y += 1
        y += 1

        # Unit info
        if unit:
            self._section_header(y, x0, " UNIT ")
            y += 1
            owner_color = CP_PLAYER1 if unit.owner == 0 else CP_PLAYER2
            owner_name = state.players[unit.owner].name
            sym = UNIT_SYMBOLS.get(unit.type_key, "?")
            safe_addstr(self.stdscr, y, x0,
                        f" [{sym}] {unit.name}  ({owner_name})".ljust(SIDEBAR_W),
                        curses.color_pair(owner_color) | curses.A_BOLD); y += 1
            # Premium HP bar — gradient blocks for partial fills.
            bar_w = 10
            ratio = unit.hp / MAX_HP
            full = int(ratio * bar_w)
            frac = ratio * bar_w - full
            tip = "▓" if frac >= 0.66 else ("▒" if frac >= 0.33 else ("░" if frac > 0 else ""))
            bar = "█" * full + tip
            bar = bar.ljust(bar_w, "·")[:bar_w]
            hp_color = CP_HP_LOW if unit.hp <= 4 else CP_HP_HIGH
            safe_addstr(self.stdscr, y, x0, f" HP  ▐{bar}▌ {unit.hp:2d}/10",
                        curses.color_pair(hp_color) | curses.A_BOLD); y += 1
            safe_addstr(self.stdscr, y, x0,
                        f" Move   {unit.type.movement}  ({unit.type.move_type})".ljust(SIDEBAR_W),
                        curses.color_pair(CP_MENU)); y += 1
            range_str = f"{unit.type.min_range}-{unit.type.max_range}"
            if unit.type.indirect:
                range_str += "  (indirect)"
            safe_addstr(self.stdscr, y, x0,
                        f" Range  {range_str}".ljust(SIDEBAR_W),
                        curses.color_pair(CP_MENU)); y += 1
            if unit.capturing > 0:
                cap_w = 10
                cap_full = int(unit.capturing / CAPTURE_HP * cap_w)
                cap_bar = "▓" * cap_full + "░" * (cap_w - cap_full)
                safe_addstr(self.stdscr, y, x0,
                            f" ⚑   ▐{cap_bar}▌ {unit.capturing:2d}/{CAPTURE_HP}".ljust(SIDEBAR_W),
                            curses.color_pair(CP_FUNDS) | curses.A_BOLD); y += 1
            if unit.moved:
                safe_addstr(self.stdscr, y, x0, " ░ acted this turn ░".ljust(SIDEBAR_W),
                            curses.color_pair(CP_MENU) | curses.A_DIM); y += 1
            y += 1

        # Legend pinned to bottom of sidebar.
        bottom_y = MAP_AREA_H - 5
        if bottom_y > y:
            y = bottom_y
        if y < MAP_AREA_H - 1:
            self._section_header(y, x0, " LEGEND ")
            y += 1
        legend = [
            ("[i]Inf [M]Mch [r]Rcn",    CP_MENU),
            ("[T]Tnk [A]Art",            CP_MENU),
            ("▰ P1 red   ▰ P2 cyan",    CP_MENU),
        ]
        for line, c in legend:
            if y >= MAP_AREA_H:
                break
            safe_addstr(self.stdscr, y, x0, " " + line.ljust(SIDEBAR_W - 1),
                        curses.color_pair(c))
            y += 1

    # ---------- overlays: action menu, build menu ----------

    def draw_action_menu(self, state):
        items = state.action_menu
        if not items:
            return
        w = max(12, max(len(s) for s in items) + 4)
        h = len(items) + 2
        # Position near cursor in map area
        oy, ox = self.map_origin
        sx = ox + state.cursor[0] * TILE_W + TILE_W
        sy = oy + state.cursor[1] * TILE_H
        # Clamp into screen
        max_y, max_x = self.stdscr.getmaxyx()
        if sx + w >= MAP_AREA_W:
            sx = ox + state.cursor[0] * TILE_W - w
        if sx < 0:
            sx = 0
        if sy + h >= MAP_AREA_H + 1:
            sy = MAP_AREA_H + 1 - h
        self._draw_box(sy, sx, h, w)
        for i, label in enumerate(items):
            attr = curses.color_pair(CP_MENU_SEL) | curses.A_BOLD if i == state.menu_idx else curses.color_pair(CP_MENU)
            safe_addstr(self.stdscr, sy + 1 + i, sx + 1, f" {label}".ljust(w - 2), attr)

    def draw_build_menu(self, state):
        items = state.build_units
        funds = state.current_player.funds
        labels = [f"{UNIT_TYPES[k].name:<10} £{UNIT_TYPES[k].cost}"
                  for k in items]
        w = max(24, max(len(s) for s in labels) + 4 if labels else 24)
        h = len(items) + 4
        sx = 2
        sy = 2
        self._draw_box(sy, sx, h, w)
        safe_addstr(self.stdscr, sy, sx + 2, " BUILD UNIT ",
                    curses.color_pair(CP_HEADER) | curses.A_BOLD)
        safe_addstr(self.stdscr, sy + 1, sx + 1,
                    f" Funds: £{funds}".ljust(w - 2),
                    curses.color_pair(CP_FUNDS) | curses.A_BOLD)
        for i, label in enumerate(labels):
            attr = curses.color_pair(CP_MENU_SEL) | curses.A_BOLD if i == state.menu_idx else curses.color_pair(CP_MENU)
            safe_addstr(self.stdscr, sy + 2 + i, sx + 1, f" {label}".ljust(w - 2), attr)
        safe_addstr(self.stdscr, sy + h - 1, sx + 1,
                    " Enter:build  Esc:cancel".ljust(w - 2),
                    curses.color_pair(CP_MENU) | curses.A_DIM)

    # ---------- helpers ----------

    def _draw_box(self, y, x, h, w):
        attr = curses.color_pair(CP_BORDER) | curses.A_BOLD
        safe_addstr(self.stdscr, y, x, "╔" + "═" * (w - 2) + "╗", attr)
        for i in range(1, h - 1):
            safe_addstr(self.stdscr, y + i, x, "║", attr)
            safe_addstr(self.stdscr, y + i, x + w - 1, "║", attr)
        safe_addstr(self.stdscr, y + h - 1, x, "╚" + "═" * (w - 2) + "╝", attr)

    def _hline(self, y, x, w):
        safe_addstr(self.stdscr, y, x, "═" * w, curses.color_pair(CP_BORDER))

    def _section_header(self, y, x, label):
        """Render a sidebar section header like ▰▰▰ LABEL ▰▰▰▰▰▰…"""
        bar_attr = curses.color_pair(CP_BORDER) | curses.A_BOLD
        label_attr = curses.color_pair(CP_HEADER) | curses.A_BOLD
        lead = "▰▰▰"
        safe_addstr(self.stdscr, y, x, lead, bar_attr)
        safe_addstr(self.stdscr, y, x + len(lead), label, label_attr)
        tail_x = x + len(lead) + len(label)
        tail_w = SIDEBAR_W - (len(lead) + len(label))
        if tail_w > 0:
            safe_addstr(self.stdscr, y, tail_x, "▰" * tail_w, bar_attr)

    # ---------- splash screens ----------

    def draw_title_screen(self, options, selected_idx):
        self.stdscr.erase()
        max_y, max_x = self.stdscr.getmaxyx()
        # Title art — alternating shadow colors row by row for depth.
        start_y = max(1, (max_y - len(TITLE_LINES) - 6 - len(options)) // 2)
        for i, line in enumerate(TITLE_LINES):
            x = max(0, (max_x - len(line)) // 2)
            # Top half-rows in bright red, bottom rows DIM red for shadow.
            attr = curses.color_pair(CP_PLAYER1) | curses.A_BOLD
            if i >= 4 and i < 6:
                attr = curses.color_pair(CP_PLAYER1) | curses.A_DIM
            if i >= 6:
                attr = curses.color_pair(CP_FUNDS) | curses.A_BOLD
            safe_addstr(self.stdscr, start_y + i, x, line, attr)
        sub_y = start_y + len(TITLE_LINES) + 1
        sx = max(0, (max_x - len(SUBTITLE)) // 2)
        safe_addstr(self.stdscr, sub_y, sx, SUBTITLE,
                    curses.color_pair(CP_FUNDS) | curses.A_BOLD)

        # Menu — wrap selection in heavy chevrons.
        menu_y = sub_y + 3
        for i, opt in enumerate(options):
            if i == selected_idx:
                label = f" ▶  {opt}  ◀ "
                attr = curses.color_pair(CP_MENU_SEL) | curses.A_BOLD
            else:
                label = f"    {opt}    "
                attr = curses.color_pair(CP_MENU)
            x = max(0, (max_x - len(label)) // 2)
            safe_addstr(self.stdscr, menu_y + i, x, label, attr)

        # Footer
        footer = "▱  Arrows to move  ·  Enter to select  ·  Q to quit  ▱"
        safe_addstr(self.stdscr, max_y - 2, max(0, (max_x - len(footer)) // 2),
                    footer, curses.color_pair(CP_MENU) | curses.A_DIM)

    def draw_map_select_screen(self, maps, names, selected_idx):
        self.stdscr.erase()
        max_y, max_x = self.stdscr.getmaxyx()
        title = "  SELECT MAP  "
        safe_addstr(self.stdscr, 2, max(0, (max_x - len(title)) // 2), title,
                    curses.color_pair(CP_HEADER) | curses.A_BOLD)
        for i, name in enumerate(names):
            label = f"  {i + 1}. {name}  "
            x = max(0, (max_x - len(label)) // 2)
            attr = (curses.color_pair(CP_MENU_SEL) | curses.A_BOLD
                    if i == selected_idx else curses.color_pair(CP_MENU))
            safe_addstr(self.stdscr, 5 + i * 2, x, label, attr)
        # Mini preview of selected map
        m = maps[selected_idx]
        preview_y = 5 + len(names) * 2 + 2
        legend = f"  {m.name}  ({m.w}x{m.h})  "
        safe_addstr(self.stdscr, preview_y, max(0, (max_x - len(legend)) // 2), legend,
                    curses.color_pair(CP_FUNDS) | curses.A_BOLD)
        # Render mini map (1 char per tile)
        mini_w = m.w
        mini_h = m.h
        px = max(0, (max_x - mini_w) // 2)
        py = preview_y + 2
        for y in range(mini_h):
            for x in range(mini_w):
                t = m.get(x, y)
                ch, attr = self._mini_char(t)
                safe_addstr(self.stdscr, py + y, px + x, ch, attr)
        footer = "Arrows: choose  Enter: start  Esc/Q: back"
        safe_addstr(self.stdscr, max_y - 2, max(0, (max_x - len(footer)) // 2),
                    footer, curses.color_pair(CP_MENU) | curses.A_DIM)

    def _mini_char(self, tile):
        if tile.terrain_key == "plain":
            return ".", curses.color_pair(CP_PLAINS)
        if tile.terrain_key == "forest":
            return "♣", curses.color_pair(CP_FOREST) | curses.A_BOLD
        if tile.terrain_key == "mountain":
            return "▲", curses.color_pair(CP_MOUNTAIN)
        if tile.terrain_key == "road":
            return "=", curses.color_pair(CP_ROAD)
        if tile.terrain_key == "river":
            return "≈", curses.color_pair(CP_RIVER)
        if tile.terrain_key == "sea":
            return "≋", curses.color_pair(CP_SEA)
        if tile.terrain_key == "hq":
            c = CP_PLAYER1_BUILDING if tile.owner == 0 else (
                CP_PLAYER2_BUILDING if tile.owner == 1 else CP_NEUTRAL_BUILDING)
            return "H", curses.color_pair(c) | curses.A_BOLD
        if tile.terrain_key == "city":
            c = CP_PLAYER1_BUILDING if tile.owner == 0 else (
                CP_PLAYER2_BUILDING if tile.owner == 1 else CP_NEUTRAL_BUILDING)
            return "C", curses.color_pair(c) | curses.A_BOLD
        if tile.terrain_key == "factory":
            c = CP_PLAYER1_BUILDING if tile.owner == 0 else (
                CP_PLAYER2_BUILDING if tile.owner == 1 else CP_NEUTRAL_BUILDING)
            return "F", curses.color_pair(c) | curses.A_BOLD
        return "?", curses.color_pair(CP_DEFAULT)

    def draw_help_screen(self):
        self.stdscr.erase()
        max_y, max_x = self.stdscr.getmaxyx()
        lines = [
            "  COMMAND WARS - QUICK GUIDE  ",
            "",
            "Objective:",
            "  Capture the enemy HQ, or eliminate all their units and factories.",
            "",
            "Controls:",
            "  Arrow keys / hjkl  - Move cursor",
            "  Enter / Space      - Select unit, confirm action",
            "  Esc / Q            - Cancel / back",
            "  E                  - End turn",
            "",
            "Units:",
            "  [i] Infantry   1000  - 3 move, can capture",
            "  [M] Mech       3000  - 2 move, can capture, strong vs vehicles",
            "  [r] Recon      4000  - 8 move (wheels), best vs infantry",
            "  [T] Tank       7000  - 6 move (treads), versatile",
            "  [A] Artillery  6000  - 5 move, range 2-3 (indirect, no counter)",
            "",
            "Economy:",
            "  Each owned HQ/city/factory yields 1000 funds per turn.",
            "  Build units at your factories. Captured factories become yours.",
            "",
            "Combat:",
            "  Damage scales with attacker HP and is reduced by defender terrain.",
            "  Adjacent direct-attack units counter. Indirect units never counter.",
            "",
            "Press any key to return.",
        ]
        start_y = max(1, (max_y - len(lines)) // 2)
        for i, line in enumerate(lines):
            attr = curses.color_pair(CP_MENU)
            if i == 0:
                attr = curses.color_pair(CP_HEADER) | curses.A_BOLD
            x = max(0, (max_x - 70) // 2)
            safe_addstr(self.stdscr, start_y + i, x, line, attr)

    def draw_game_over_screen(self, state):
        self.stdscr.erase()
        max_y, max_x = self.stdscr.getmaxyx()
        if state.winner is None:
            banner = ["Game Aborted"]
            color = CP_DEFAULT
        elif state.winner.is_human:
            banner = VICTORY_BANNER
            color = CP_VICTORY
        else:
            banner = DEFEAT_BANNER
            color = CP_DEFEAT
        start_y = max(2, (max_y - len(banner) - 6) // 2)
        # Top decorative bar
        deco_top = "▰" * min(max_x - 4, max(len(l) for l in banner) + 8)
        safe_addstr(self.stdscr, start_y - 2,
                    max(0, (max_x - len(deco_top)) // 2),
                    deco_top, curses.color_pair(color) | curses.A_BOLD)
        for i, line in enumerate(banner):
            x = max(0, (max_x - len(line)) // 2)
            # Bottom two rows DIM for a drop-shadow effect.
            attr = curses.color_pair(color) | curses.A_BOLD
            if i >= 4:
                attr = curses.color_pair(color) | curses.A_DIM
            safe_addstr(self.stdscr, start_y + i, x, line, attr)
        safe_addstr(self.stdscr, start_y + len(banner),
                    max(0, (max_x - len(deco_top)) // 2),
                    deco_top, curses.color_pair(color) | curses.A_BOLD)
        sub = f"  ◆  WINNER:  {state.winner.name.upper()}  ◆  " if state.winner else "No winner"
        sx = max(0, (max_x - len(sub)) // 2)
        safe_addstr(self.stdscr, start_y + len(banner) + 2, sx, sub,
                    curses.color_pair(CP_FUNDS) | curses.A_BOLD | curses.A_REVERSE)
        footer = "▱  Press any key to return to title  ▱"
        safe_addstr(self.stdscr, max_y - 2, max(0, (max_x - len(footer)) // 2),
                    footer, curses.color_pair(CP_MENU) | curses.A_DIM)
