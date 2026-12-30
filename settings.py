"""Shared configuration for the Bomberman game."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSET_DIR = ROOT_DIR / "assets"

TILE_SIZE = 48
MAP_COLUMNS = 15
MAP_ROWS = 13
HUD_HEIGHT = 96
SCREEN_WIDTH = 960
SCREEN_HEIGHT = MAP_ROWS * TILE_SIZE + HUD_HEIGHT
FPS = 60

PLAYER_SPEED = 198.0
ENEMY_SPEEDS = (98.0, 118.0, 138.0, 158.0)
BOMB_FUSE = 2.0
BOMB_RANGE = 2
EXPLOSION_DURATION = 0.48
LEVEL_DURATION = 180.0

COLORS = {
    "background": (18, 22, 31),
    "panel": (26, 32, 43),
    "text": (245, 239, 216),
    "muted": (164, 174, 183),
    "accent": (255, 195, 74),
    "danger": (226, 73, 65),
    "grass": (44, 104, 72),
    "solid": (78, 83, 91),
    "destructible": (145, 88, 52),
    "explosion": (255, 157, 41),
}
