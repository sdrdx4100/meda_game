import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT
from src.core.state_manager import GameState
from src.core import save_manager
from src.ui.widgets import draw_text, draw_panel, Menu


class PauseMenuState(GameState):
    transparent = True

    def on_enter(self, **kwargs):
        self.menu = Menu(["セーブする", "タイトルに戻る", "閉じる"],
                          SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 - 60, line_height=40, size=22)
        self.message = ""

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.app.states.pop()
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            self._select()

    def _select(self):
        choice = self.menu.selected()
        if choice == "セーブする":
            save_manager.save_game(self.app.game_data)
            self.message = "セーブしました。"
        elif choice == "タイトルに戻る":
            from src.states.title_state import TitleState
            self.app.states.pop()  # pause menu
            self.app.states.replace(TitleState(self.app))
        elif choice == "閉じる":
            self.app.states.pop()

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 - 90, 260, 200)
        draw_panel(surface, panel)
        draw_text(surface, "メニュー", (panel.centerx, panel.y + 12), size=20, color=(240, 210, 90), align="center")
        self.menu.draw(surface)
        if self.message:
            draw_text(surface, self.message, (panel.centerx, panel.bottom - 30), size=14,
                      color=(150, 230, 150), align="center")
