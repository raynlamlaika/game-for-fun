from pathlib import Path

import pygame

from settings import ASSET_DIR, COLORS, TILE_SIZE


ASSET_FILES = {
    "player_idle": ("player", "player_idle.png"),
    "player_up": ("player", "player_up.png"),
    "player_down": ("player", "player_down.png"),
    "player_left": ("player", "player_left.png"),
    "player_right": ("player", "player_right.png"),
    "player_hit": ("player", "player_hit.png"),
    "enemy_red": ("enemies", "enemy_red.png"),
    "enemy_blue": ("enemies", "enemy_blue.png"),
    "enemy_green": ("enemies", "enemy_green.png"),
    "enemy_yellow": ("enemies", "enemy_yellow.png"),
    "grass": ("tiles", "grass.png"),
    "wall_solid": ("tiles", "wall_solid.png"),
    "wall_destructible": ("tiles", "wall_destructible.png"),
    "wall_destroyed": ("tiles", "wall_destroyed.png"),
    "bomb": ("bombs", "bomb.png"),
    "bomb_animated": ("bombs", "bomb_animated.png"),
    "explosion_center": ("explosions", "explosion_center.png"),
    "explosion_horizontal": ("explosions", "explosion_horizontal.png"),
    "explosion_vertical": ("explosions", "explosion_vertical.png"),
    "explosion_up": ("explosions", "explosion_up.png"),
    "explosion_down": ("explosions", "explosion_down.png"),
    "explosion_left": ("explosions", "explosion_left.png"),
    "explosion_right": ("explosions", "explosion_right.png"),
    "heart": ("ui", "heart.png"),
    "clock": ("ui", "clock.png"),
    "bomb_icon": ("ui", "bomb_icon.png"),
    "game_logo": ("ui", "game_logo.png"),
    "background": ("ui", "background.png"),
    "cover_start": ("ui", "cover_start.png"),
    "cover_game_over": ("ui", "cover_game_over.png"),
}


class AssetManager:
    """Loads user-provided images; missing images get labeled color placeholders."""

    def __init__(self, asset_dir: Path = ASSET_DIR, tile_size: int = TILE_SIZE):
        self.asset_dir = asset_dir
        self.tile_size = tile_size
        self._images = {}
        self._sizes = {}
        for key in ASSET_FILES:
            self.load(key)

    def load(self, key: str) -> pygame.Surface:
        if key not in ASSET_FILES:
            raise KeyError(f"Unknown asset key: {key}")
        if key not in self._images:
            category, filename = ASSET_FILES[key]
            path = self.asset_dir / category / filename
            try:
                image = pygame.image.load(str(path)).convert_alpha()
                self._images[key] = image
            except (pygame.error, FileNotFoundError):
                self._images[key] = self._placeholder(key)
        return self._images[key]

    def image(self, key: str, size: tuple[int, int] | None = None) -> pygame.Surface:
        image = self.load(key)
        target = size or (self.tile_size, self.tile_size)
        cache_key = (key, target)
        if cache_key not in self._sizes:
            if image.get_size() == target:
                self._sizes[cache_key] = image
            else:
                self._sizes[cache_key] = pygame.transform.smoothscale(image, target)
        return self._sizes[cache_key]

    def _placeholder(self, key: str) -> pygame.Surface:
        colors = {
            "grass": COLORS["grass"],
            "wall_solid": COLORS["solid"],
            "wall_destructible": COLORS["destructible"],
            "wall_destroyed": (81, 118, 79),
            "bomb": (42, 44, 52),
            "bomb_animated": (72, 48, 48),
            "explosion_center": (255, 176, 49),
            "explosion_horizontal": (245, 132, 38),
            "explosion_vertical": (245, 132, 38),
            "explosion_up": (255, 176, 49),
            "explosion_down": (255, 176, 49),
            "explosion_left": (255, 176, 49),
            "explosion_right": (255, 176, 49),
            "enemy_red": (190, 62, 62),
            "enemy_blue": (60, 120, 198),
            "enemy_green": (63, 160, 92),
            "enemy_yellow": (210, 170, 53),
        }
        surface = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
        surface.fill(colors.get(key, (87, 100, 120)))
        pygame.draw.rect(surface, (20, 24, 31), surface.get_rect(), 2)
        words = key.split("_")
        font_size = 10
        font = pygame.font.Font(None, font_size)
        while font_size > 7 and any(font.size(word)[0] > self.tile_size - 4 for word in words):
            font_size -= 1
            font = pygame.font.Font(None, font_size)
        line_height = font.get_linesize()
        first_y = (self.tile_size - len(words) * line_height) // 2
        for index, word in enumerate(words):
            label = font.render(word, True, (255, 255, 255))
            surface.blit(
                label,
                label.get_rect(center=(self.tile_size // 2, first_y + index * line_height + line_height // 2)),
            )
        return surface
