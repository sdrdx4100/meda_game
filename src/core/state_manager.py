"""Stack based game state manager.

Each state on the stack receives update/draw calls (top of stack only,
unless it declares itself transparent, in which case states beneath it
are also drawn - useful for dialogue/menu overlays on top of the
overworld or battle scenes).
"""


class GameState:
    """Base class for all game states."""

    #: If True, the state below this one on the stack is still drawn
    #: (used for overlay-style states like dialogue boxes or pause menus).
    transparent = False

    def __init__(self, app):
        self.app = app

    def on_enter(self, **kwargs):
        """Called once when the state becomes the top of the stack."""

    def on_exit(self):
        """Called once when the state is popped off the stack."""

    def on_resume(self, **kwargs):
        """Called when a state above this one is popped, returning focus here."""

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass


class StateManager:
    def __init__(self, app):
        self.app = app
        self._stack: list[GameState] = []

    @property
    def current(self):
        return self._stack[-1] if self._stack else None

    def push(self, state: GameState, **kwargs):
        self._stack.append(state)
        state.on_enter(**kwargs)

    def pop(self, **kwargs):
        if not self._stack:
            return
        state = self._stack.pop()
        state.on_exit()
        if self._stack:
            self._stack[-1].on_resume(**kwargs)

    def replace(self, state: GameState, **kwargs):
        self.pop()
        self.push(state, **kwargs)

    def handle_event(self, event):
        if self._stack:
            self._stack[-1].handle_event(event)

    def update(self, dt):
        if self._stack:
            self._stack[-1].update(dt)

    def draw(self, surface):
        # draw from the deepest opaque state upward so overlays composite correctly
        start = len(self._stack) - 1
        while start > 0 and self._stack[start].transparent:
            start -= 1
        for state in self._stack[start:]:
            state.draw(surface)

    def is_empty(self):
        return not self._stack
