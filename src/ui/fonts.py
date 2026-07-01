"""Japanese-capable font loading with sensible fallbacks.

Windows ships Meiryo / Yu Gothic / MS Gothic, all of which render
Japanese correctly. We try a list of candidates via SysFont and fall
back to pygame's default font (which cannot render Japanese glyphs,
but keeps the game from crashing on non-Windows systems).
"""

import pygame

_CANDIDATES = ["yugothic", "meiryo", "msgothic", "msyahei", "notosanscjkjp", "arial"]

_cache: dict[tuple[int, bool], pygame.font.Font] = {}


def _find_font_name():
    available = pygame.font.get_fonts()
    for name in _CANDIDATES:
        if name in available:
            return name
    return None


_resolved_name = None
_resolved = False


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    global _resolved_name, _resolved
    if not _resolved:
        _resolved_name = _find_font_name()
        _resolved = True

    key = (size, bold)
    if key in _cache:
        return _cache[key]

    if _resolved_name:
        font = pygame.font.SysFont(_resolved_name, size, bold=bold)
    else:
        font = pygame.font.Font(None, size)
    _cache[key] = font
    return font
