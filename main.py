"""Entry point for GEAR FIGHTERS."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.app import App
from src.states.title_state import TitleState


def main():
    app = App()
    app.run(TitleState(app))


if __name__ == "__main__":
    main()
