"""ASCII art assets: terrain tiles, unit symbols, banners.

All terrain tiles are exactly TILE_W (3) chars wide and TILE_H (2) rows tall.
Title and banner art uses the ANSI Shadow FIGlet family for a premium look.
"""

# Each terrain tile is a tuple (top_row, bottom_row), each exactly 3 chars wide.
# Half-blocks (▀ ▄ █) and shading (░ ▒ ▓) give each terrain its own silhouette
# even before color is applied — important for colour-blind / mono terminals.
TERRAIN_ART = {
    "plain":    ("·`·", "`·`"),    # sparse grass speckle
    "forest":   ("▲▲▲", "▟█▙"),    # canopy + trunk
    "mountain": ("▗▙▖", "▟█▙"),    # twin peak silhouette
    "road":     ("═══", "═══"),    # paved double line
    "river":    ("≈≋≈", "≋≈≋"),    # flowing water
    "sea":      ("▒▓▒", "▓▒▓"),    # deep shaded water
    "city":     ("▟█▙", "▐█▌"),    # building with base
    "hq":       ("▟▲▙", "▐█▌"),    # fortified HQ
    "factory":  ("▟╳▙", "▐█▌"),    # smokestack factory
}

# Single-char unit symbols (rendered inside "[X]" in team color)
UNIT_SYMBOLS = {
    "infantry":  "i",
    "mech":      "M",
    "recon":     "r",
    "tank":      "T",
    "artillery": "A",
}

# COMMAND title — ANSI Shadow FIGlet font (~64 cols, fits 80-col terminals).
# "WARS" is rendered as a smaller spaced sub-line for visual hierarchy.
TITLE_LINES = [
    " ██████╗ ██████╗ ███╗   ███╗███╗   ███╗ █████╗ ███╗   ██╗██████╗ ",
    "██╔════╝██╔═══██╗████╗ ████║████╗ ████║██╔══██╗████╗  ██║██╔══██╗",
    "██║     ██║   ██║██╔████╔██║██╔████╔██║███████║██╔██╗ ██║██║  ██║",
    "██║     ██║   ██║██║╚██╔╝██║██║╚██╔╝██║██╔══██║██║╚██╗██║██║  ██║",
    "╚██████╗╚██████╔╝██║ ╚═╝ ██║██║ ╚═╝ ██║██║  ██║██║ ╚████║██████╔╝",
    " ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝ ",
    "                                                                ",
    "          ▓▓▓▓▓  W  ░  A  ░  R  ░  S  ▓▓▓▓▓                     ",
]

SUBTITLE = "▰▱▰▱  TACTICAL TERMINAL EDITION  ·  v1.0  ·  powered by curses  ▰▱▰▱"

# VICTORY in ANSI Shadow (56 cols)
VICTORY_BANNER = [
    "██╗   ██╗██╗ ██████╗████████╗ ██████╗ ██████╗ ██╗   ██╗",
    "██║   ██║██║██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗╚██╗ ██╔╝",
    "██║   ██║██║██║        ██║   ██║   ██║██████╔╝ ╚████╔╝ ",
    "╚██╗ ██╔╝██║██║        ██║   ██║   ██║██╔══██╗  ╚██╔╝  ",
    " ╚████╔╝ ██║╚██████╗   ██║   ╚██████╔╝██║  ██║   ██║   ",
    "  ╚═══╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ",
]

# DEFEAT in ANSI Shadow (49 cols)
DEFEAT_BANNER = [
    "██████╗ ███████╗███████╗███████╗ █████╗ ████████╗",
    "██╔══██╗██╔════╝██╔════╝██╔════╝██╔══██╗╚══██╔══╝",
    "██║  ██║█████╗  █████╗  █████╗  ███████║   ██║   ",
    "██║  ██║██╔══╝  ██╔══╝  ██╔══╝  ██╔══██║   ██║   ",
    "██████╔╝███████╗██║     ███████╗██║  ██║   ██║   ",
    "╚═════╝ ╚══════╝╚═╝     ╚══════╝╚═╝  ╚═╝   ╚═╝   ",
]
