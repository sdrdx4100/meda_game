"""Overworld actors: the player avatar and static/NPC sprites."""

import pygame

from src.core.constants import TILE_SIZE

MOVE_DURATION = 0.14  # seconds to slide one tile

DIR_UP, DIR_DOWN, DIR_LEFT, DIR_RIGHT = "up", "down", "left", "right"


class Actor:
    def __init__(self, tx: int, ty: int, color, label: str = ""):
        self.tile_x = tx
        self.tile_y = ty
        self.color = color
        self.label = label
        self.facing = DIR_DOWN
        self.moving = False
        self.move_timer = 0.0
        self.from_px = (tx * TILE_SIZE, ty * TILE_SIZE)
        self.to_px = self.from_px

    @property
    def pixel_pos(self):
        if not self.moving:
            return (self.tile_x * TILE_SIZE, self.tile_y * TILE_SIZE)
        t = min(1.0, self.move_timer / MOVE_DURATION)
        fx, fy = self.from_px
        tx, ty = self.to_px
        return (fx + (tx - fx) * t, fy + (ty - fy) * t)

    def start_move(self, dx: int, dy: int):
        self.from_px = (self.tile_x * TILE_SIZE, self.tile_y * TILE_SIZE)
        self.tile_x += dx
        self.tile_y += dy
        self.to_px = (self.tile_x * TILE_SIZE, self.tile_y * TILE_SIZE)
        self.moving = True
        self.move_timer = 0.0
        if dx > 0:
            self.facing = DIR_RIGHT
        elif dx < 0:
            self.facing = DIR_LEFT
        elif dy > 0:
            self.facing = DIR_DOWN
        elif dy < 0:
            self.facing = DIR_UP

    def update(self, dt: float):
        if self.moving:
            self.move_timer += dt
            if self.move_timer >= MOVE_DURATION:
                self.moving = False
                self.move_timer = 0.0

    def draw(self, surface: pygame.Surface):
        px, py = self.pixel_pos
        cx = int(px + TILE_SIZE / 2)
        cy = int(py + TILE_SIZE / 2)
        body_rect = pygame.Rect(0, 0, TILE_SIZE - 8, TILE_SIZE - 8)
        body_rect.center = (cx, cy)
        pygame.draw.rect(surface, self.color, body_rect, border_radius=6)
        pygame.draw.rect(surface, (20, 20, 24), body_rect, 2, border_radius=6)
        # facing indicator (small triangle/eye)
        eye_off = {
            DIR_DOWN: (0, 6), DIR_UP: (0, -6), DIR_LEFT: (-6, 0), DIR_RIGHT: (6, 0),
        }[self.facing]
        pygame.draw.circle(surface, (255, 255, 255), (cx + eye_off[0], cy + eye_off[1]), 3)


class PlayerActor(Actor):
    def __init__(self, tx, ty):
        super().__init__(tx, ty, (90, 200, 240), "PLAYER")
