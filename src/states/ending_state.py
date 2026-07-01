import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT, YELLOW, WHITE, CYAN
from src.core.state_manager import GameState
from src.core import save_manager
from src.ui.widgets import draw_text

CREDITS = [
    "『タイラント』は機能を停止した。",
    "廃棄工場に静寂が戻る。",
    "",
    "パイロットたちの活躍により、",
    "町には再び平和が訪れた。",
    "",
    "- GEAR FIGHTERS -",
    "",
    "END",
]


class EndingState(GameState):
    def on_enter(self, **kwargs):
        self.t = 0.0
        save_manager.delete_save()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            from src.states.title_state import TitleState
            self.app.states.replace(TitleState(self.app))

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.fill((8, 8, 16))
        y = SCREEN_HEIGHT - int(self.t * 40)
        for i, line in enumerate(CREDITS):
            color = YELLOW if line == "- GEAR FIGHTERS -" else WHITE
            draw_text(surface, line, (SCREEN_WIDTH // 2, y + i * 40), size=26, color=color, align="center")
        draw_text(surface, "Enter/Space/Z でタイトルへ", (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30), size=16,
                  color=CYAN, align="center")
