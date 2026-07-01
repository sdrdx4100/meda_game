import math

import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, CYAN, GAME_TITLE
from src.core.state_manager import GameState
from src.core.game_data import GameData
from src.core import save_manager
from src.ui.widgets import draw_text, draw_panel, Menu


class TitleState(GameState):
    def on_enter(self, **kwargs):
        self.t = 0.0
        self._rebuild_menu()

    def _rebuild_menu(self):
        items = ["はじめから"]
        if save_manager.has_save():
            items.append("つづきから")
        items.append("おわる")
        self.menu = Menu(items, SCREEN_WIDTH // 2 - 80, 400, line_height=42, size=26)
        self.message = ""

    def on_resume(self, **kwargs):
        self._rebuild_menu()

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            self._select()

    def _select(self):
        choice = self.menu.selected()
        if choice == "はじめから":
            self.app.game_data = GameData()
            from src.states.overworld_state import OverworldState
            self.app.states.replace(OverworldState(self.app))
        elif choice == "つづきから":
            gd = save_manager.load_game()
            if gd is None:
                self.message = "セーブデータが見つかりません。"
                return
            self.app.game_data = gd
            from src.states.overworld_state import OverworldState
            self.app.states.replace(OverworldState(self.app))
        elif choice == "おわる":
            self.app.quit()

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.fill((14, 16, 26))
        # decorative floating gears (simple circles) for a bit of life
        for i in range(6):
            cx = 100 + i * 150
            cy = 140 + int(math.sin(self.t * 1.3 + i) * 20)
            pygame.draw.circle(surface, (40, 46, 70), (cx, cy), 34, 4)
            pygame.draw.circle(surface, (40, 46, 70), (cx, cy), 6)

        draw_text(surface, GAME_TITLE, (SCREEN_WIDTH // 2, 220), size=48, color=YELLOW,
                  bold=True, align="center")
        draw_text(surface, "-メダロット風 パーツバトルRPG-", (SCREEN_WIDTH // 2, 280), size=20,
                  color=CYAN, align="center")

        panel = pygame.Rect(SCREEN_WIDTH // 2 - 160, 370, 320, 40 + 42 * len(self.menu.items))
        draw_panel(surface, panel)
        self.menu.draw(surface)

        if self.message:
            draw_text(surface, self.message, (SCREEN_WIDTH // 2, panel.bottom + 16), size=16,
                      color=(240, 120, 120), align="center")

        draw_text(surface, "矢印キー:選択  Enter/Z:決定", (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40),
                  size=16, color=WHITE, align="center")
