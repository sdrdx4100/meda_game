"""Top level application object: owns the window, clock and state stack."""

import pygame

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE
from src.core.state_manager import StateManager


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.states = StateManager(self)

        # Shared mutable game state; created on New Game / Load Game.
        self.game_data = None
        # Set by overworld before entering battle, read by battle_state.
        self.pending_encounter = None  # {"encounter_id":..., "map_id":..., "index":...}

    def quit(self):
        self.running = False

    def run(self, initial_state):
        self.states.push(initial_state)
        while self.running and not self.states.is_empty():
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)  # avoid spiral-of-death on hitches

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.states.handle_event(event)

            self.states.update(dt)
            self.states.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
