import random
from enum import Enum, auto

import pygame

from settings import MAP_COLUMNS, MAP_ROWS, SCREEN_WIDTH, TILE_SIZE


class TileType(Enum):
    EMPTY = auto()
    SOLID_WALL = auto()
    DESTRUCTIBLE_WALL = auto()
    PLAYER = auto()
    ENEMY = auto()
    BOMB = auto()
    EXPLOSION = auto()
    POWER_UP = auto()


class MapManager:
    """Owns the static tile grid and provides world/tile collision helpers."""

    def __init__(self, columns: int = MAP_COLUMNS, rows: int = MAP_ROWS):
        self.columns = columns
        self.rows = rows
        self.offset_x = (SCREEN_WIDTH - columns * TILE_SIZE) // 2
        self.offset_y = 0
        self.tiles: list[list[TileType]] = []
        self.generate(1)

    def generate(self, level: int, seed: int | None = None) -> list[tuple[int, int]]:
        rng = random.Random(seed)
        self.tiles = [[TileType.EMPTY for _ in range(self.columns)] for _ in range(self.rows)]
        for y in range(self.rows):
            for x in range(self.columns):
                if x == 0 or y == 0 or x == self.columns - 1 or y == self.rows - 1:
                    self.tiles[y][x] = TileType.SOLID_WALL
                elif x % 2 == 0 and y % 2 == 0:
                    self.tiles[y][x] = TileType.SOLID_WALL

        # Keep the spawn pocket and its escape routes free of breakable blocks.
        safe = {(1, 1), (2, 1), (1, 2), (3, 1), (1, 3)}
        for y in range(1, self.rows - 1):
            for x in range(1, self.columns - 1):
                if self.tiles[y][x] is TileType.EMPTY and (x, y) not in safe:
                    density = min(0.47, 0.30 + max(0, level - 1) * 0.025)
                    if rng.random() < density:
                        self.tiles[y][x] = TileType.DESTRUCTIBLE_WALL
        for x in range(1, self.columns - 1):
            self.tiles[1][x] = TileType.EMPTY

        candidates = [
            (x, 1)
            for x in range(5, self.columns - 1)
            if self.tiles[1][x] is TileType.EMPTY
        ]
        rng.shuffle(candidates)
        return candidates

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.columns and 0 <= y < self.rows

    def tile_at(self, x: int, y: int) -> TileType:
        if not self.in_bounds(x, y):
            return TileType.SOLID_WALL
        return self.tiles[y][x]

    def set_tile(self, x: int, y: int, tile: TileType) -> None:
        if self.in_bounds(x, y):
            self.tiles[y][x] = tile

    def world_to_tile(self, pos: tuple[float, float]) -> tuple[int, int]:
        x = int((pos[0] - self.offset_x) // TILE_SIZE)
        y = int((pos[1] - self.offset_y) // TILE_SIZE)
        return x, y

    def tile_center(self, x: int, y: int) -> tuple[float, float]:
        return (
            self.offset_x + x * TILE_SIZE + TILE_SIZE / 2,
            self.offset_y + y * TILE_SIZE + TILE_SIZE / 2,
        )

    def solid_at_world(self, rect: pygame.Rect) -> bool:
        left = (rect.left - self.offset_x) // TILE_SIZE
        right = (rect.right - 1 - self.offset_x) // TILE_SIZE
        top = (rect.top - self.offset_y) // TILE_SIZE
        bottom = (rect.bottom - 1 - self.offset_y) // TILE_SIZE
        for y in range(top, bottom + 1):
            for x in range(left, right + 1):
                if self.tile_at(x, y) in (TileType.SOLID_WALL, TileType.DESTRUCTIBLE_WALL):
                    return True
        return False

    def render(self, surface: pygame.Surface, assets) -> None:
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                rect = pygame.Rect(
                    self.offset_x + x * TILE_SIZE,
                    self.offset_y + y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                )
                surface.blit(assets.image("grass"), rect)
                if tile is TileType.SOLID_WALL:
                    surface.blit(assets.image("wall_solid"), rect)
                elif tile is TileType.DESTRUCTIBLE_WALL:
                    surface.blit(assets.image("wall_destructible"), rect)
