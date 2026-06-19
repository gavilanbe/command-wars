"""Game constants."""

# Tile rendering (each map cell occupies this many chars on screen)
TILE_W = 3
TILE_H = 2

# Default map dimensions (in tiles)
MAP_W = 15
MAP_H = 10

# Screen layout (in chars)
MAP_AREA_W = MAP_W * TILE_W   # 45
MAP_AREA_H = MAP_H * TILE_H   # 20
SIDEBAR_X = MAP_AREA_W + 2     # x position where sidebar starts
SIDEBAR_W = 33                 # sidebar width
MIN_SCREEN_W = SIDEBAR_X + SIDEBAR_W
MIN_SCREEN_H = MAP_AREA_H + 4  # header + map + footer + margin

# Game balance
MAX_HP = 10
CAPTURE_HP = 20
CITY_INCOME = 1000
HQ_INCOME = 1000
FACTORY_INCOME = 1000
STARTING_FUNDS = 4000

# Players
P1 = 0
P2 = 1
NEUTRAL = -1

# Color pair ids
CP_DEFAULT = 1
CP_PLAYER1 = 2
CP_PLAYER2 = 3
CP_NEUTRAL = 4
CP_PLAINS = 5
CP_FOREST = 6
CP_MOUNTAIN = 7
CP_ROAD = 8
CP_RIVER = 9
CP_SEA = 10
CP_CURSOR = 11
CP_MOVE_RANGE = 12
CP_ATTACK_RANGE = 13
CP_SELECTED = 14
CP_FUNDS = 15
CP_PLAYER1_UNIT = 16
CP_PLAYER2_UNIT = 17
CP_PLAYER1_BUILDING = 18
CP_PLAYER2_BUILDING = 19
CP_NEUTRAL_BUILDING = 20
CP_HEADER = 21
CP_HP_HIGH = 22
CP_HP_LOW = 23
CP_MENU = 24
CP_MENU_SEL = 25
CP_BORDER = 26
CP_VICTORY = 27
CP_DEFEAT = 28
