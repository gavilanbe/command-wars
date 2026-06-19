#!/usr/bin/env python3
"""Command Wars - Terminal turn-based strategy game.

Run with: python3 main.py
"""

import locale
import sys

from command_wars.engine import main

if __name__ == "__main__":
    locale.setlocale(locale.LC_ALL, "")
    try:
        main()
    except KeyboardInterrupt:
        print("\nGame interrupted.")
        sys.exit(0)
