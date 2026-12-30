import random

import pygame

from game.asset_manager import AssetManager
from game.bomb import BombManager
from game.enemy import Enemy
from game.game_state import GameState
from game.hud import HUD
from game.map_manager import MapManager
from game.player import Player
from settings import COLORS, LEVEL_DURATION, SCREEN_HEIGHT, SCREEN_WIDTH, TILE_SIZE


class BombermanGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Bomberman")
        self.window_scale = 1.0
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._display = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT),
            pygame.RESIZABLE,
        )
        self.clock = pygame.time.Clock()
        self.assets = AssetManager()
        self.hud = HUD()
        self.game_map = MapManager()
        self.state = GameState.MAIN_MENU
        self.score = 0
        self.level = 1
        self.elapsed = 0.0
        self.time_left = LEVEL_DURATION
        self.player = None
        self.enemies = []
        self.bombs = BombManager()
        self.hit_effect_timer = 0.0
        self.hit_effect_position = None
        self.running = True
        self.font = pygame.font.Font(None, 34)
        self.title_font = pygame.font.Font(None, 72)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000.0, 0.05)
            self._events()
            if self.state is GameState.PLAYING:
                self._update(dt)
            self._render()
            pygame.transform.smoothscale(
                self.screen,
                self._display.get_size(),
                self._display,
            )
            pygame.display.flip()
        pygame.quit()

    def _resize_window(self, direction: int):
        scales = (0.75, 1.0, 1.25, 1.5)
        nearest = min(range(len(scales)), key=lambda i: abs(scales[i] - self.window_scale))
        next_index = max(0, min(len(scales) - 1, nearest + direction))
        self.window_scale = scales[next_index]
        size = (
            round(SCREEN_WIDTH * self.window_scale),
            round(SCREEN_HEIGHT * self.window_scale),
        )
        self._display = pygame.display.set_mode(size, pygame.RESIZABLE)

    def _events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                display_width, display_height = self._display.get_size()
                logical_pos = (
                    event.pos[0] * SCREEN_WIDTH // display_width,
                    event.pos[1] * SCREEN_HEIGHT // display_height,
                )
                action = self.hud.resize_action(logical_pos)
                if action:
                    self._resize_window(action)
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    self._resize_window(1)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    self._resize_window(-1)
                elif self.state is GameState.MAIN_MENU:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._start_new_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                elif self.state is GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_SPACE:
                        self._place_bomb()
                elif self.state is GameState.PAUSED:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_r:
                        self._start_new_game()
                elif self.state is GameState.LEVEL_COMPLETED:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._start_level(self.level + 1)
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MAIN_MENU
                elif self.state is GameState.GAME_OVER:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                        self._start_new_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MAIN_MENU

    def _start_new_game(self):
        self.score = 0
        self._start_level(1)

    def _start_level(self, level: int):
        self.level = level
        self.time_left = LEVEL_DURATION
        self.elapsed = 0.0
        self.hit_effect_timer = 0.0
        self.hit_effect_position = None
        rng = random.Random(level * 7919)
        spawn_tiles = self.game_map.generate(level, seed=level * 7919)
        self.player = Player(self.game_map.tile_center(1, 1))
        if level > 1:
            self.player.lives = getattr(self, "_lives", 3)
            self.player.bomb_range = min(5, 2 + (level - 1) // 3)
        enemy_count = min(3 + level, len(spawn_tiles))
        self.enemies = [
            Enemy(
                spawn_tiles[i], i % 4, level, rng,
                (self.game_map.offset_x, self.game_map.offset_y),
            )
            for i in range(enemy_count)
        ]
        self.bombs = BombManager()
        self.state = GameState.PLAYING

    def _place_bomb(self):
        tile = self.game_map.world_to_tile((self.player.x, self.player.y))
        if self.bombs.place(tile, self.player.bomb_range):
            self.bombs.bomb_limit = self.player.bomb_limit

    def _update(self, dt: float):
        self.elapsed += dt
        self.time_left -= dt
        self.hit_effect_timer = max(0.0, self.hit_effect_timer - dt)
        self.player.update(dt, pygame.key.get_pressed(), self.game_map, self.bombs.bombs)
        self.bombs.update(dt, self.game_map)
        dangerous = self.bombs.explosions
        player_tile = self.game_map.world_to_tile((self.player.x, self.player.y))
        for enemy in self.enemies:
            enemy.update(dt, self.game_map, self.bombs.bombs, dangerous, player_tile)

        if self.player.invulnerable <= 0 and player_tile in dangerous:
            self._hurt_player()
        for enemy in self.enemies:
            enemy_tile = self.game_map.world_to_tile((enemy.x, enemy.y))
            if enemy.alive and enemy_tile in dangerous:
                enemy.alive = False
                self.score += 100 * self.level
        self.enemies = [enemy for enemy in self.enemies if enemy.alive]

        player_rect = self.player.rect
        if self.player.invulnerable <= 0 and any(player_rect.colliderect(e.rect) for e in self.enemies):
            self._hurt_player(show_hit_effect=True)

        if self.player.lives <= 0:
            self.state = GameState.GAME_OVER
        elif not self.enemies:
            self._lives = self.player.lives
            self.score += max(0, int(self.time_left)) * 10
            self.state = GameState.LEVEL_COMPLETED
        elif self.time_left <= 0:
            self._lives = self.player.lives - 1
            if self._lives <= 0:
                self.state = GameState.GAME_OVER
            else:
                self._start_level(self.level)

    def _hurt_player(self, show_hit_effect: bool = False):
        if self.player.damage():
            self._lives = self.player.lives
            if show_hit_effect:
                self.hit_effect_position = (self.player.x, self.player.y)
                self.hit_effect_timer = 0.45
            if self.player.lives > 0:
                self.player.x, self.player.y = self.game_map.tile_center(1, 1)

    def _render(self):
        self.screen.fill(COLORS["background"])
        if self.state is GameState.MAIN_MENU:
            self.screen.blit(
                self.assets.image("background", (SCREEN_WIDTH, SCREEN_HEIGHT)),
                (0, 0),
            )
            self._overlay("BOMBERMAN", "Press ENTER to start    |    ESC to quit")
            self.hud.render_resize_buttons(self.screen)
            return

        self.game_map.render(self.screen, self.assets)
        self.bombs.render(self.screen, self.assets, self.game_map, self.elapsed)
        for enemy in self.enemies:
            enemy.render(self.screen, self.assets)
        if self.player:
            self.player.render(self.screen, self.assets, self.game_map)
        if self.hit_effect_timer > 0 and self.hit_effect_position:
            hit_image = self.assets.image("player_hit", (TILE_SIZE, TILE_SIZE))
            self.screen.blit(
                hit_image,
                hit_image.get_rect(
                    center=(round(self.hit_effect_position[0]), round(self.hit_effect_position[1]))
                ),
            )
        self.hud.render(
            self.screen, self.assets, self.score, self.player.lives,
            self.time_left, self.level, len(self.enemies),
        )

        overlays = {
            GameState.PAUSED: ("PAUSED", "ESC / ENTER to resume    •    R to restart"),
            GameState.LEVEL_COMPLETED: ("LEVEL CLEARED!", "Press ENTER for the next level"),
            GameState.GAME_OVER: ("GAME OVER", f"Final score: {self.score}    •    ENTER to restart"),
        }
        if self.state in overlays:
            if self.state is GameState.GAME_OVER:
                self._overlay(*overlays[self.state], dim=True, image_key="game_over_photo")
            else:
                self._overlay(*overlays[self.state], dim=True)
        self.hud.render_resize_buttons(self.screen)

    def _overlay(self, title: str, subtitle: str, dim: bool = False, image_key: str | None = None):
        if dim:
            shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 175))
            self.screen.blit(shade, (0, 0))
        else:
            logo = self.assets.image("game_logo", (320, 140))
            self.screen.blit(logo, logo.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 110)))

        title_y = SCREEN_HEIGHT // 2 - 15
        subtitle_y = SCREEN_HEIGHT // 2 + 38
        if image_key:
            image = self.assets.load(image_key)
            max_size = (216, 288)
            scale = min(max_size[0] / image.get_width(), max_size[1] / image.get_height())
            image_size = (round(image.get_width() * scale), round(image.get_height() * scale))
            image = pygame.transform.smoothscale(image, image_size)
            self.screen.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80)))
            title_y = SCREEN_HEIGHT // 2 + 150
            subtitle_y = SCREEN_HEIGHT // 2 + 195

        title_image = self.title_font.render(title, True, COLORS["accent"])
        sub_image = self.font.render(subtitle, True, COLORS["text"])
        self.screen.blit(title_image, title_image.get_rect(center=(SCREEN_WIDTH // 2, title_y)))
        self.screen.blit(sub_image, sub_image.get_rect(center=(SCREEN_WIDTH // 2, subtitle_y)))

