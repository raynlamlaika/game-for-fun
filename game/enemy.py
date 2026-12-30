import random

import pygame

from game.map_manager import TileType
from settings import ENEMY_SPEEDS, TILE_SIZE


ENEMY_ASSETS = ("enemy_red", "enemy_blue", "enemy_green", "enemy_yellow")


class Enemy:
    def __init__(
        self, tile: tuple[int, int], kind: int, level: int, rng: random.Random,
        offset: tuple[int, int] = (0, 0),
    ):
        self.tile = tile
        self.kind = kind % len(ENEMY_ASSETS)
        self.x = offset[0] + tile[0] * TILE_SIZE + TILE_SIZE / 2
        self.y = offset[1] + tile[1] * TILE_SIZE + TILE_SIZE / 2
        self.speed = ENEMY_SPEEDS[self.kind] + min(level - 1, 8) * 3.5
        self.rng = rng
        self.direction = self.rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        self.turn_time = self.rng.uniform(0.5, 1.5)
        self.size = 25
        self.alive = True

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x - self.size / 2), round(self.y - self.size / 2), self.size, self.size)

    def update(self, dt: float, game_map, bombs, explosions, player_tile) -> None:
        self.turn_time -= dt
        current_tile = game_map.world_to_tile((self.x, self.y))
        candidates = self._safe_directions(current_tile, game_map, bombs, explosions)
        if self.turn_time <= 0 or self.direction not in candidates:
            if candidates:
                # The yellow type more often selects a direction toward the player.
                if self.kind == 3 and self.rng.random() < 0.6:
                    candidates.sort(key=lambda d: abs(current_tile[0] + d[0] - player_tile[0]) +
                                    abs(current_tile[1] + d[1] - player_tile[1]))
                    self.direction = candidates[0]
                else:
                    self.direction = self.rng.choice(candidates)
            self.turn_time = self.rng.uniform(0.55, 1.35)

        old_x, old_y = self.x, self.y
        self.x += self.direction[0] * self.speed * dt
        self.y += self.direction[1] * self.speed * dt
        if game_map.solid_at_world(self.rect) or any(
            self.rect.colliderect(b.rect_for(game_map)) for b in bombs
        ):
            self.x, self.y = old_x, old_y
            self.turn_time = 0

    def _safe_directions(self, tile, game_map, bombs, explosions) -> list[tuple[int, int]]:
        options = []
        for direction in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = tile[0] + direction[0], tile[1] + direction[1]
            if game_map.tile_at(x, y) is not TileType.EMPTY:
                continue
            if (x, y) in explosions or any(b.tile == (x, y) for b in bombs):
                continue
            options.append(direction)
        return options

    def render(self, surface: pygame.Surface, assets) -> None:
        image = assets.image(ENEMY_ASSETS[self.kind], (TILE_SIZE - 10, TILE_SIZE - 10))
        surface.blit(image, image.get_rect(center=(round(self.x), round(self.y))))
