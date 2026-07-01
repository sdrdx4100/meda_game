import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT
from src.core.state_manager import GameState
from src.ui.widgets import TextBox


class DialogueState(GameState):
    transparent = True

    def on_enter(self, lines=None, speaker="", on_finish=None, **kwargs):
        rect = pygame.Rect(40, SCREEN_HEIGHT - 170, SCREEN_WIDTH - 80, 140)
        self.box = TextBox(rect)
        self.box.start(lines or [], speaker)
        self.on_finish = on_finish

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            done = self.box.advance()
            if done:
                cb = self.on_finish
                self.app.states.pop()
                if cb:
                    cb()

    def update(self, dt):
        self.box.update(dt)

    def draw(self, surface):
        self.box.draw(surface)
