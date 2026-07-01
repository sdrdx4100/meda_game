"""Tile grid rendering & collision queries for a loaded map."""

import pygame

from src.core.constants import TILE_SIZE
from src.data.maps import TILE_WALKABLE, TILE_COLOR


class TileMap:
    def __init__(self, map_data: dict):
        self.map_data = map_data
        self.grid = map_data["grid"]
        self.height = len(self.grid)
        self.width = len(self.grid[0])
        self._surface = self._render_static()

    def _render_static(self) -> pygame.Surface:
        surf = pygame.Surface((self.width * TILE_SIZE, self.height * TILE_SIZE))
        for y, row in enumerate(self.grid):
            for x, ch in enumerate(row):
                color = TILE_COLOR.get(ch, (0, 0, 0))
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(surf, color, rect)
                # subtle grid line for readability
                pygame.draw.rect(surf, (0, 0, 0, 0), rect, 1)
        return surf

    def is_walkable(self, tx: int, ty: int) -> bool:
        if tx < 0 or ty < 0 or ty >= self.height or tx >= self.width:
            return False
        ch = self.grid[ty][tx]
        return TILE_WALKABLE.get(ch, False)

    def draw(self, surface: pygame.Surface):
        surface.blit(self._surface, (0, 0))
