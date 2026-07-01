"""Headless smoke test: drives the real App/state stack via synthetic pygame
events to exercise title -> overworld -> battle -> shop/equip -> save/load.
Not a pytest unit test (needs a live display driver, even if dummy) - run
directly: `python tests/smoke_test.py`.
"""

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame

from src.core.app import App
from src.states.title_state import TitleState


def press(app, key):
    ev = pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="")
    app.states.handle_event(ev)


def tick(app, n=1, dt=0.05):
    for _ in range(n):
        app.states.update(dt)
        app.states.draw(app.screen)


def top_name(app):
    return app.states.current.__class__.__name__


def run_battle(app, map_id, encounter_id, is_boss=False, max_steps=6000):
    """Push a BattleState for the given encounter, always confirm the first
    (auto-skipped-to-first-enabled) menu option, then acknowledge every
    overlay (result banner, and GameOverState on a loss) exactly like a real
    player mashing confirm would, until control returns to a stable state."""
    from src.states.battle_state import BattleState

    app.game_data.heal_party()
    app.pending_encounter = {
        "map_id": map_id, "index": 0, "encounter_id": encounter_id,
        "respawn": True, "is_boss": is_boss,
    }
    battle = BattleState(app)
    app.states.push(battle)
    tick(app)

    steps = 0
    while not battle.engine.finished and steps < max_steps:
        if battle.engine.awaiting_command is not None and battle.ui_phase is not None:
            press(app, pygame.K_RETURN)  # Menu now defaults to the first *enabled* option
        tick(app, n=1, dt=0.05)
        steps += 1
    assert battle.engine.finished, f"{encounter_id} did not resolve in {max_steps} ticks"
    print(f"OK: encounter '{encounter_id}' resolved as '{battle.engine.result}' in {steps} ticks")

    # acknowledge result banner, then any follow-up overlay (GameOverState on
    # a loss). GameOverState ignores confirm for its first 0.4s (to prevent
    # accidental instant-skip), so give each attempt enough ticks to clear that.
    for _ in range(5):
        if top_name(app) not in ("BattleState", "GameOverState"):
            break
        press(app, pygame.K_RETURN)
        tick(app, n=10)
    return battle


def main():
    app = App()
    app.states.push(TitleState(app))
    tick(app)
    assert top_name(app) == "TitleState"

    # New Game -> Overworld
    press(app, pygame.K_RETURN)
    tick(app)
    assert top_name(app) == "OverworldState", app.states.current
    print("OK: title -> new game -> overworld")

    ow = app.states.current
    start_pos = (ow.player.tile_x, ow.player.tile_y)

    # pygame.key.get_pressed() reflects SDL's internal key state, which is
    # only updated by real OS-level events, not synthetic Event objects
    # handed to handle_event() directly - so drive movement through the
    # same method the real held-key polling in update() calls.
    for _ in range(3):
        ow._attempt_move(0, 1)
        tick(app, n=6)
    assert (ow.player.tile_x, ow.player.tile_y) != start_pos
    print("OK: player moved from", start_pos, "to", (ow.player.tile_x, ow.player.tile_y))

    # open and close pause menu, save game
    press(app, pygame.K_ESCAPE)
    tick(app)
    assert top_name(app) == "PauseMenuState"
    press(app, pygame.K_RETURN)  # セーブする
    tick(app)
    press(app, pygame.K_ESCAPE)
    tick(app)
    assert top_name(app) == "OverworldState"
    print("OK: pause menu + save")

    from src.core import save_manager
    assert save_manager.has_save()
    loaded = save_manager.load_game()
    assert loaded is not None and len(loaded.party) == 2
    print("OK: save/load round trip")

    # --- shop: buy then sell a part -------------------------------------------------
    from src.states.shop_state import ShopState
    money_before = app.game_data.money
    shop = ShopState(app)
    app.states.push(shop)
    tick(app)
    press(app, pygame.K_RETURN)   # 買う
    tick(app)
    press(app, pygame.K_RETURN)   # category: 頭部
    tick(app)
    press(app, pygame.K_RETURN)   # buy first head item in list
    tick(app)
    assert app.game_data.money < money_before or "足りない" in shop.message
    print("OK: shop buy flow, message:", shop.message)
    press(app, pygame.K_ESCAPE)   # back to category
    press(app, pygame.K_ESCAPE)   # back to main
    tick(app)
    press(app, pygame.K_DOWN)     # 売る
    tick(app)
    press(app, pygame.K_RETURN)
    tick(app)
    if shop.mode == "sell_list" and len(shop.sell_items) > 0:
        press(app, pygame.K_RETURN)
        tick(app)
        print("OK: shop sell flow, message:", shop.message)
    # menu depth varies depending on whether a sale happened (selling
    # rebuilds the sell list rather than returning to the main menu), so
    # back out repeatedly until the shop state itself is popped.
    for _ in range(4):
        if top_name(app) == "OverworldState":
            break
        press(app, pygame.K_ESCAPE)
        tick(app)
    assert top_name(app) == "OverworldState"

    # --- equip menu: swap a part on the first party robot -----------------------------
    from src.states.equip_state import EquipState
    equip = EquipState(app)
    app.states.push(equip)
    tick(app)
    press(app, pygame.K_RETURN)  # pick first robot
    tick(app)
    press(app, pygame.K_RETURN)  # pick "head" slot (first in PART_SLOTS)
    tick(app)
    if equip.mode == "part" and len(equip.part_choices) > 0:
        press(app, pygame.K_RETURN)
        tick(app)
        print("OK: equip flow, message:", equip.message)
    # menu depth after the steps above varies depending on whether an equip
    # happened, so just back out repeatedly until Overworld is reached again.
    for _ in range(5):
        if top_name(app) == "OverworldState":
            break
        press(app, pygame.K_ESCAPE)
        tick(app)
    assert top_name(app) == "OverworldState", f"stuck at {top_name(app)}"

    # --- run every encounter (including the boss) to validate map/battle wiring -------
    for map_id, encounter_id in [
        ("field", "field_junk"), ("field", "field_wolf"), ("field", "field_duo"),
        ("dungeon", "dungeon_driller"), ("dungeon", "dungeon_eagle"), ("dungeon", "dungeon_twins"),
    ]:
        run_battle(app, map_id, encounter_id)
        assert top_name(app) == "OverworldState", f"after {encounter_id}, stuck at {top_name(app)}"

    run_battle(app, "boss_room", "boss_tyrant", is_boss=True)
    print("OK: after boss fight, top state:", top_name(app))
    assert top_name(app) in ("OverworldState", "EndingState")

    # cleanup save file created during this smoke test
    save_manager.delete_save()

    print("ALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
