"""Menu screens: title, map selection, help, game over."""

import curses

from .map_data import MAPS, MAP_ORDER


def _navigate(stdscr, n_options):
    """Return (action, index). action in {'up','down','select','cancel','quit'}."""
    while True:
        k = stdscr.getch()
        if k in (curses.KEY_UP, ord("k")):
            return ("up", None)
        if k in (curses.KEY_DOWN, ord("j")):
            return ("down", None)
        if k in (10, 13, curses.KEY_ENTER, ord(" ")):
            return ("select", None)
        if k in (27, ord("q"), ord("Q")):
            return ("cancel", None)


def title_menu(stdscr, renderer):
    options = ["New Game", "How to Play", "Quit"]
    idx = 0
    while True:
        renderer.draw_title_screen(options, idx)
        stdscr.refresh()
        action, _ = _navigate(stdscr, len(options))
        if action == "up":
            idx = (idx - 1) % len(options)
        elif action == "down":
            idx = (idx + 1) % len(options)
        elif action == "select":
            if idx == 0:
                return "new_game"
            if idx == 1:
                return "help"
            if idx == 2:
                return "quit"
        elif action == "cancel":
            return "quit"


def map_select_menu(stdscr, renderer):
    keys = MAP_ORDER
    maps = [MAPS[k] for k in keys]
    names = [m.name for m in maps]
    idx = 0
    while True:
        renderer.draw_map_select_screen(maps, names, idx)
        stdscr.refresh()
        action, _ = _navigate(stdscr, len(keys))
        if action == "up":
            idx = (idx - 1) % len(keys)
        elif action == "down":
            idx = (idx + 1) % len(keys)
        elif action == "select":
            return keys[idx]
        elif action == "cancel":
            return None


def show_help(stdscr, renderer):
    renderer.draw_help_screen()
    stdscr.refresh()
    stdscr.getch()


def show_game_over(stdscr, renderer, state):
    renderer.draw_game_over_screen(state)
    stdscr.refresh()
    stdscr.getch()
