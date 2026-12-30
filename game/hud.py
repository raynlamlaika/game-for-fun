import pygame

from settings import COLORS, HUD_HEIGHT, MAP_ROWS, SCREEN_WIDTH, TILE_SIZE


class HUD:
    def __init__(self):
        self.font = pygame.font.Font(None, 27)
        self.small_font = pygame.font.Font(None, 21)
        self.smaller_rect = pygame.Rect(SCREEN_WIDTH - 112, 0, 46, 38)
        self.bigger_rect = pygame.Rect(SCREEN_WIDTH - 58, 0, 46, 38)

    def render(self, surface, assets, score, lives, time_left, level, enemies):
        y = TILE_SIZE * MAP_ROWS
        panel = pygame.Rect(0, y, SCREEN_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(surface, COLORS["panel"], panel)
        pygame.draw.line(surface, (73, 83, 96), (0, y), (SCREEN_WIDTH, y), 2)
        self._label(surface, f"SCORE  {score:06d}", 25, y + 18, COLORS["text"])
        self._label(surface, f"LEVEL  {level}", 220, y + 18, COLORS["text"])
        self._label(surface, f"ENEMIES  {enemies}", 340, y + 18, COLORS["text"])
        self._label(surface, f"TIME  {max(0, int(time_left)):03d}", 505, y + 18,
                    COLORS["danger"] if time_left < 30 else COLORS["text"])
        surface.blit(assets.image("bomb_icon", (20, 20)), (645, y + 18))
        surface.blit(assets.image("clock", (20, 20)), (477, y + 18))
        heart = assets.image("heart", (22, 22))
        for i in range(lives):
            surface.blit(heart, (25 + i * 27, y + 47))
        self._label(surface, f"LIVES  {lives}", 112, y + 49, COLORS["muted"], small=True)
        self.render_resize_buttons(surface)

    def render_resize_buttons(self, surface):
        y = TILE_SIZE * MAP_ROWS + 47
        smaller = pygame.Rect(SCREEN_WIDTH - 112, y, 46, 38)
        bigger = pygame.Rect(SCREEN_WIDTH - 58, y, 46, 38)
        self.smaller_rect = smaller
        self.bigger_rect = bigger

        for rect, label in ((smaller, "-"), (bigger, "+")):
            pygame.draw.rect(surface, (54, 62, 74), rect, border_radius=6)
            pygame.draw.rect(surface, COLORS["accent"], rect, 2, border_radius=6)
            text = self.font.render(label, True, COLORS["text"])
            surface.blit(text, text.get_rect(center=rect.center))

    def resize_action(self, position):
        if self.smaller_rect.collidepoint(position):
            return -1
        if self.bigger_rect.collidepoint(position):
            return 1
        return 0

    def _label(self, surface, text, x, y, color, small=False):
        font = self.small_font if small else self.font
        surface.blit(font.render(text, True, color), (x, y))
