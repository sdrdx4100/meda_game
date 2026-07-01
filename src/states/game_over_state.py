import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT, RED, WHITE
from src.core.state_manager import GameState
from src.ui.widgets import draw_text, draw_panel


class GameOverState(GameState):
    transparent = True

    def on_enter(self, **kwargs):
        self.timer = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            if self.timer > 0.4:
                self.app.states.pop()

    def update(self, dt):
        self.timer += dt

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surface.blit(overlay, (0, 0))
        panel = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 80, 440, 160)
        draw_panel(surface, panel, border=RED)
        draw_text(surface, "全機、機能停止…", (panel.centerx, panel.y + 30), size=30, color=RED,
                  bold=True, align="center")
        draw_text(surface, "ガレージタウンへ撤退し、機体は修理された。", (panel.centerx, panel.y + 80),
                  size=16, color=WHITE, align="center")
        draw_text(surface, "Enter/Space/Z", (panel.centerx, panel.y + 120), size=14,
                  color=(200, 200, 200), align="center")
