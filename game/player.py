import pygame

from settings import PLAYER_SPEED, TILE_SIZE


class Player:
    def __init__(self, center: tuple[float, float]):
        self.x, self.y = center
        self.speed = PLAYER_SPEED
        self.direction = "down"
        self.lives = 3
        self.invulnerable = 0.0
        self.bomb_limit = 2
        self.bomb_range = 2
        self.alive = True
        self.size = 27
        self.escaped_bombs: set[tuple[int, int]] = set()
        self.moving = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x - self.size / 2), round(self.y - self.size / 2), self.size, self.size)

    def update(self, dt: float, keys, game_map, bombs) -> None:
        if self.invulnerable > 0:
            self.invulnerable = max(0.0, self.invulnerable - dt)
        dx = float(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - float(
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        dy = float(keys[pygame.K_DOWN] or keys[pygame.K_s]) - float(
            keys[pygame.K_UP] or keys[pygame.K_w]
        )
        if dx and dy:
            dx *= 0.70710678
            dy *= 0.70710678
        self.moving = bool(dx or dy)
        if dx:
            self.direction = "right" if dx > 0 else "left"
        elif dy:
            self.direction = "down" if dy > 0 else "up"

        bomb_tiles = {bomb.tile for bomb in bombs}
        self.escaped_bombs.intersection_update(bomb_tiles)
        for axis, amount in (("x", dx * self.speed * dt), ("y", dy * self.speed * dt)):
            if amount == 0:
                continue
            old = getattr(self, axis)
            old_tile = game_map.world_to_tile((self.x, self.y))
            setattr(self, axis, old + amount)
            rect = self.rect
            blocked = game_map.solid_at_world(rect)
            for bomb in bombs:
                if bomb.tile not in self.escaped_bombs and old_tile != bomb.tile and rect.colliderect(
                    bomb.rect_for(game_map)
                ):
                    blocked = True
                    break
            if blocked:
                setattr(self, axis, old)
            else:
                new_tile = game_map.world_to_tile((self.x, self.y))
                for bomb in bombs:
                    if old_tile == bomb.tile and new_tile != bomb.tile:
                        self.escaped_bombs.add(bomb.tile)
        for bomb in bombs:
            if bomb.tile in self.escaped_bombs and not self.rect.colliderect(bomb.rect_for(game_map)):
                self.escaped_bombs.discard(bomb.tile)

    def damage(self) -> bool:
        if self.invulnerable > 0:
            return False
        self.lives -= 1
        self.invulnerable = 1.7
        return True

    def render(self, surface: pygame.Surface, assets, game_map) -> None:
        if self.invulnerable > 0 and int(self.invulnerable * 12) % 2 == 0:
            return
        key = f"player_{self.direction}" if self.moving else "player_idle"
        image = assets.image(key, (TILE_SIZE - 8, TILE_SIZE - 8))
        surface.blit(image, image.get_rect(center=(round(self.x), round(self.y))))
