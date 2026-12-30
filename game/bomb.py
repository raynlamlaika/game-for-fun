from dataclasses import dataclass

import pygame

from game.map_manager import TileType
from settings import BOMB_FUSE, EXPLOSION_DURATION, TILE_SIZE


@dataclass
class Bomb:
    tile: tuple[int, int]
    fuse: float
    blast_range: int

    def rect_for(self, game_map) -> pygame.Rect:
        x, y = self.tile
        return pygame.Rect(
            game_map.offset_x + x * TILE_SIZE + 9,
            game_map.offset_y + y * TILE_SIZE + 9,
            TILE_SIZE - 18,
            TILE_SIZE - 18,
        )


class BombManager:
    def __init__(self):
        self.bombs: list[Bomb] = []
        self.explosions: dict[tuple[int, int], float] = {}
        self.bomb_limit = 2

    def place(self, tile: tuple[int, int], blast_range: int) -> bool:
        if len(self.bombs) >= self._bomb_limit or any(b.tile == tile for b in self.bombs):
            return False
        self.bombs.append(Bomb(tile, BOMB_FUSE, blast_range))
        return True

    @property
    def _bomb_limit(self) -> int:
        return getattr(self, "bomb_limit", 1)

    def update(self, dt: float, game_map) -> set[tuple[int, int]]:
        self.explosions = {
            tile: remaining - dt
            for tile, remaining in self.explosions.items()
            if remaining - dt > 0
        }
        for bomb in self.bombs:
            bomb.fuse -= dt
        queue = [bomb for bomb in self.bombs if bomb.fuse <= 0]
        newly_exploded: set[tuple[int, int]] = set()
        while queue:
            bomb = queue.pop()
            if bomb not in self.bombs:
                continue
            self.bombs.remove(bomb)
            cells = self._blast_cells(bomb, game_map)
            newly_exploded.update(cells)
            for other in list(self.bombs):
                if other.tile in cells:
                    other.fuse = 0
                    queue.append(other)
            for cell in cells:
                self.explosions[cell] = EXPLOSION_DURATION
        return newly_exploded

    def _blast_cells(self, bomb: Bomb, game_map) -> set[tuple[int, int]]:
        cells = {bomb.tile}
        x0, y0 = bomb.tile
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for distance in range(1, bomb.blast_range + 1):
                tile = (x0 + dx * distance, y0 + dy * distance)
                kind = game_map.tile_at(*tile)
                if kind is TileType.SOLID_WALL:
                    break
                cells.add(tile)
                if kind is TileType.DESTRUCTIBLE_WALL:
                    game_map.set_tile(*tile, TileType.EMPTY)
                    break
        return cells

    def render(self, surface: pygame.Surface, assets, game_map, time: float) -> None:
        for bomb in self.bombs:
            key = "bomb_animated" if int(time * 8) % 2 else "bomb"
            rect = pygame.Rect(
                game_map.offset_x + bomb.tile[0] * TILE_SIZE + 4,
                game_map.offset_y + bomb.tile[1] * TILE_SIZE + 4,
                TILE_SIZE - 8,
                TILE_SIZE - 8,
            )
            surface.blit(assets.image(key, rect.size), rect)

        active = set(self.explosions)
        for x, y in active:
            center = (game_map.offset_x + x * TILE_SIZE + TILE_SIZE // 2,
                      game_map.offset_y + y * TILE_SIZE + TILE_SIZE // 2)
            left = (x - 1, y) in active
            right = (x + 1, y) in active
            up = (x, y - 1) in active
            down = (x, y + 1) in active
            if (left or right) and (up or down):
                key = "explosion_center"
            elif left or right:
                key = "explosion_horizontal" if left and right else (
                    "explosion_left" if right else "explosion_right"
                )
            elif up or down:
                key = "explosion_vertical" if up and down else (
                    "explosion_up" if down else "explosion_down"
                )
            else:
                key = "explosion_center"
            image = assets.image(key, (TILE_SIZE, TILE_SIZE))
            surface.blit(image, image.get_rect(center=center))
