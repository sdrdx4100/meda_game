"""Small reusable drawing / UI helpers built on top of pygame primitives."""

import pygame

from src.core.constants import (
    PANEL_BG, PANEL_BORDER, WHITE, YELLOW, HP_GREEN, HP_YELLOW, HP_RED,
)
from src.ui.fonts import get_font


def draw_text(surface, text, pos, size=20, color=WHITE, bold=False, shadow=True, align="left"):
    font = get_font(size, bold)
    surf = font.render(text, True, color)
    x, y = pos
    if align == "center":
        x -= surf.get_width() // 2
    elif align == "right":
        x -= surf.get_width()
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        surface.blit(shadow_surf, (x + 2, y + 2))
    surface.blit(surf, (x, y))
    return surf.get_rect(topleft=(x, y))


def draw_panel(surface, rect, bg=PANEL_BG, border=PANEL_BORDER, border_width=2, radius=8, alpha=None):
    panel_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    color = (*bg, alpha) if alpha is not None else (*bg, 255)
    pygame.draw.rect(panel_surf, color, panel_surf.get_rect(), border_radius=radius)
    surface.blit(panel_surf, rect.topleft)
    pygame.draw.rect(surface, border, rect, border_width, border_radius=radius)


def bar_color_for_ratio(ratio: float):
    if ratio > 0.5:
        return HP_GREEN
    if ratio > 0.2:
        return HP_YELLOW
    return HP_RED


def draw_bar(surface, rect, ratio, fg_color=None, bg_color=(40, 40, 48), border=(200, 200, 210)):
    ratio = max(0.0, min(1.0, ratio))
    pygame.draw.rect(surface, bg_color, rect)
    if fg_color is None:
        fg_color = bar_color_for_ratio(ratio)
    fill_rect = pygame.Rect(rect.x, rect.y, int(rect.width * ratio), rect.height)
    pygame.draw.rect(surface, fg_color, fill_rect)
    pygame.draw.rect(surface, border, rect, 1)


class Menu:
    """Simple vertical selectable list menu."""

    def __init__(self, items, x, y, line_height=32, size=22, enabled_flags=None):
        """items: list[str] labels. enabled_flags: optional list[bool]."""
        self.items = items
        self.x = x
        self.y = y
        self.line_height = line_height
        self.size = size
        self.index = 0
        self.enabled_flags = enabled_flags or [True] * len(items)
        if self.enabled_flags and not self.enabled_flags[0]:
            for i, enabled in enumerate(self.enabled_flags):
                if enabled:
                    self.index = i
                    break

    def move(self, delta):
        if not self.items:
            return
        n = len(self.items)
        for _ in range(n):
            self.index = (self.index + delta) % n
            if self.enabled_flags[self.index]:
                break

    def selected(self):
        if not self.items:
            return None
        return self.items[self.index]

    def draw(self, surface):
        for i, label in enumerate(self.items):
            enabled = self.enabled_flags[i] if i < len(self.enabled_flags) else True
            color = WHITE if enabled else (100, 100, 108)
            prefix = "▶ " if i == self.index else "   "
            if i == self.index and enabled:
                color = YELLOW
            draw_text(surface, prefix + label, (self.x, self.y + i * self.line_height), size=self.size, color=color)


class TextBox:
    """Bottom-of-screen dialogue box with a typewriter reveal effect."""

    def __init__(self, rect, char_speed=45):
        self.rect = rect
        self.lines: list[str] = []
        self.index = 0
        self.char_speed = char_speed
        self.reveal_progress = 0.0
        self.speaker = ""

    def start(self, lines, speaker=""):
        self.lines = lines
        self.index = 0
        self.reveal_progress = 0.0
        self.speaker = speaker

    @property
    def current_line(self):
        if self.index < len(self.lines):
            return self.lines[self.index]
        return ""

    @property
    def fully_revealed(self):
        return self.reveal_progress >= len(self.current_line)

    def update(self, dt):
        if not self.fully_revealed:
            self.reveal_progress += self.char_speed * dt

    def advance(self) -> bool:
        """Skip to full reveal, or go to next line. Returns True if the whole box is finished."""
        if not self.fully_revealed:
            self.reveal_progress = len(self.current_line)
            return False
        self.index += 1
        self.reveal_progress = 0.0
        return self.index >= len(self.lines)

    def draw(self, surface):
        draw_panel(surface, self.rect)
        text_x = self.rect.x + 20
        text_y = self.rect.y + 16
        if self.speaker:
            draw_text(surface, self.speaker, (text_x, text_y), size=20, color=YELLOW, bold=True)
            text_y += 28
        shown = self.current_line[: int(self.reveal_progress)]
        draw_text(surface, shown, (text_x, text_y), size=20)
        if self.fully_revealed:
            hint_y = self.rect.bottom - 26
            draw_text(surface, "▼ Enter/Space", (self.rect.right - 20, hint_y), size=14,
                      color=(200, 200, 200), align="right")
