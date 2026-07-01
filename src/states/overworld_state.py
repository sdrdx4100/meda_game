import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, WHITE, YELLOW, PANEL_BG,
)
from src.core.state_manager import GameState
from src.data.maps import MAPS
from src.overworld.tilemap import TileMap
from src.overworld.actor import PlayerActor, Actor
from src.ui.widgets import draw_text, draw_panel, draw_bar

MOVE_KEYS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


class OverworldState(GameState):
    def on_enter(self, **kwargs):
        self._load_map(self.app.game_data.current_map, self.app.game_data.player_pos)
        self.hud_message = ""
        self.hud_timer = 0.0

    def on_resume(self, battle_won=None, encounter_index=None, is_boss=False, **kwargs):
        if battle_won:
            self.on_battle_won(encounter_index, is_boss)
        elif battle_won is False:
            gd = self.app.game_data
            self._load_map(gd.current_map, gd.player_pos)
            self.hud_message = "撤退した…機体は町で修理された。"
            self.hud_timer = 3.0

    def _load_map(self, map_id: str, player_tile):
        self.map_data = MAPS[map_id]
        self.tilemap = TileMap(self.map_data)
        self.player = PlayerActor(*player_tile)
        self.npcs = [
            Actor(n["x"], n["y"], n["color"], n["name"]) for n in self.map_data["npcs"]
        ]
        self.encounter_actors = []
        for i, enc in enumerate(self.map_data["encounters"]):
            if enc.get("is_boss") and self.app.game_data.flags.get("boss_defeated"):
                continue
            a = Actor(enc["x"], enc["y"], (210, 70, 70), "!")
            a.encounter_index = i
            self.encounter_actors.append(a)
        self.app.game_data.current_map = map_id

    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            from src.states.pause_menu_state import PauseMenuState
            self.app.states.push(PauseMenuState(self.app))
            return
        if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            self._try_interact()

    def _facing_tile(self):
        dx, dy = {
            "up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0),
        }[self.player.facing]
        return self.player.tile_x + dx, self.player.tile_y + dy

    def _try_interact(self):
        fx, fy = self._facing_tile()
        for npc in self.npcs:
            if npc.tile_x == fx and npc.tile_y == fy:
                self._talk_to(npc)
                return

    def _talk_to(self, npc):
        data = next(n for n in self.map_data["npcs"] if n["name"] == npc.label)
        from src.states.dialogue_state import DialogueState

        def after_dialogue():
            if data.get("shop"):
                from src.states.shop_state import ShopState
                self.app.states.push(ShopState(self.app))
            elif data.get("equip"):
                from src.states.equip_state import EquipState
                self.app.states.push(EquipState(self.app))

        self.app.states.push(DialogueState(self.app), lines=data["dialogue"], speaker=data["name"],
                              on_finish=after_dialogue)

    # ------------------------------------------------------------------
    def update(self, dt):
        self.player.update(dt)
        for npc in self.npcs:
            npc.update(dt)
        if self.hud_timer > 0:
            self.hud_timer -= dt

        if not self.player.moving:
            keys = pygame.key.get_pressed()
            dx, dy = 0, 0
            for key, vec in MOVE_KEYS.items():
                if keys[key]:
                    dx, dy = vec
                    break
            if dx or dy:
                self._attempt_move(dx, dy)

        self.app.game_data.player_pos = (self.player.tile_x, self.player.tile_y)

    def _attempt_move(self, dx, dy):
        nx, ny = self.player.tile_x + dx, self.player.tile_y + dy

        # facing updates even if the move is blocked, so players can turn in place
        if not self.tilemap.is_walkable(nx, ny):
            self.player.facing = {(0, -1): "up", (0, 1): "down", (-1, 0): "left", (1, 0): "right"}[(dx, dy)]
            return

        for npc in self.npcs:
            if npc.tile_x == nx and npc.tile_y == ny:
                self.player.facing = {(0, -1): "up", (0, 1): "down", (-1, 0): "left", (1, 0): "right"}[(dx, dy)]
                return

        for a in self.encounter_actors:
            if a.tile_x == nx and a.tile_y == ny:
                self._start_battle(a.encounter_index)
                return

        self.player.start_move(dx, dy)
        self._check_warp(nx, ny)

    def _check_warp(self, x, y):
        for w in self.map_data["warps"]:
            if w["x"] == x and w["y"] == y:
                self.app.game_data.player_pos = w["spawn"]
                self._load_map(w["target"], w["spawn"])
                return

    def _start_battle(self, encounter_index):
        self.app.pending_encounter = {
            "map_id": self.map_data["id"],
            "index": encounter_index,
            "encounter_id": self.map_data["encounters"][encounter_index]["encounter_id"],
            "respawn": self.map_data["encounters"][encounter_index].get("respawn", True),
            "is_boss": self.map_data["encounters"][encounter_index].get("is_boss", False),
        }
        from src.states.battle_state import BattleState
        self.app.states.push(BattleState(self.app))

    def on_battle_won(self, encounter_index, is_boss):
        if is_boss:
            self.app.game_data.flags["boss_defeated"] = True
        for a in self.encounter_actors:
            if a.encounter_index == encounter_index:
                self.encounter_actors.remove(a)
                break

    # ------------------------------------------------------------------
    def draw(self, surface):
        self.tilemap.draw(surface)
        for npc in self.npcs:
            npc.draw(surface)
            px, py = npc.pixel_pos
            draw_text(surface, npc.label, (px + TILE_SIZE // 2, py - 18), size=13, color=WHITE, align="center")
        for a in self.encounter_actors:
            a.draw(surface)
        self.player.draw(surface)
        self._draw_hud(surface)

    def _draw_hud(self, surface):
        gd = self.app.game_data
        panel = pygame.Rect(8, 8, 260, 26 + 24 * len(gd.party))
        draw_panel(surface, panel, alpha=200)
        draw_text(surface, f"所持金: {gd.money} G", (panel.x + 10, panel.y + 6), size=16, color=YELLOW)
        for i, robot in enumerate(gd.party):
            y = panel.y + 28 + i * 22
            ratio = robot.total_hp() / max(1, robot.total_max_hp())
            name_color = WHITE if robot.is_functional() else (150, 90, 90)
            draw_text(surface, robot.name, (panel.x + 10, y), size=14, color=name_color)
            bar_rect = pygame.Rect(panel.x + 90, y + 3, 150, 12)
            draw_bar(surface, bar_rect, ratio)

        draw_text(surface, self.map_data["name"], (SCREEN_WIDTH - 12, 14), size=18, color=WHITE, align="right")
        if self.hud_timer > 0:
            draw_text(surface, self.hud_message, (SCREEN_WIDTH // 2, 14), size=16, color=(240, 160, 160),
                      align="center")
        draw_text(surface, "Enter:話す / 調べる   Esc:メニュー", (SCREEN_WIDTH - 12, SCREEN_HEIGHT - 26),
                  size=14, color=(210, 210, 210), align="right")
