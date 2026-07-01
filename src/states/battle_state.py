import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, CYAN, RED, GREEN, PANEL_BORDER, ORANGE,
    SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS, SLOT_LABEL_JP, GAUGE_MAX,
)
from src.core.state_manager import GameState
from src.data import robots as robots_data
from src.battle.battle_engine import BattleEngine, ACTION_GUARD
from src.ui.widgets import draw_text, draw_panel, draw_bar, Menu

PART_ORDER = [SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS]

PHASE_ACTION = "action"
PHASE_TARGET_ROBOT = "target_robot"
PHASE_TARGET_PART = "target_part"


class BattleState(GameState):
    def on_enter(self, **kwargs):
        gd = self.app.game_data
        enc = self.app.pending_encounter
        self.encounter = enc
        enemy_team, money, drop, enemy_name = robots_data.build_encounter(enc["encounter_id"])
        self.enemy_group_name = enemy_name
        self.money_reward = money
        self.drop = drop

        self.player_team = gd.party
        self.engine = BattleEngine(self.player_team, enemy_team)

        self.ui_phase = None
        self.menu = None
        self.pending_slot = None
        self.pending_target_robot = None
        self.acting_robot = None
        self.target_candidates = []

        self.result_ack = False
        self.flash_timer = 0.0

    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if self.engine.finished:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                self._finish_battle()
            return

        if self.ui_phase is None:
            return

        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            self._confirm()
        elif event.key == pygame.K_ESCAPE and self.ui_phase != PHASE_ACTION:
            self._go_back()

    def _go_back(self):
        if self.ui_phase == PHASE_TARGET_PART:
            if len(self.target_candidates) > 1:
                self.ui_phase = PHASE_TARGET_ROBOT
                self._build_target_robot_menu()
            else:
                self.ui_phase = PHASE_ACTION
                self._build_action_menu()
        elif self.ui_phase == PHASE_TARGET_ROBOT:
            self.ui_phase = PHASE_ACTION
            self._build_action_menu()

    def _confirm(self):
        choice_index = self.menu.index
        if self.ui_phase == PHASE_ACTION:
            slot, label, usable = self.action_options[choice_index]
            if not usable:
                return
            self.pending_slot = slot
            if slot == ACTION_GUARD:
                self.engine.submit_player_command(ACTION_GUARD)
                self._reset_ui_phase()
                return
            self.target_candidates = [r for r in self.engine.enemies_of(self.acting_robot) if r.is_functional()]
            if len(self.target_candidates) == 1:
                self.pending_target_robot = self.target_candidates[0]
                self.ui_phase = PHASE_TARGET_PART
                self._build_target_part_menu()
            else:
                self.ui_phase = PHASE_TARGET_ROBOT
                self._build_target_robot_menu()
        elif self.ui_phase == PHASE_TARGET_ROBOT:
            self.pending_target_robot = self.target_candidates[choice_index]
            self.ui_phase = PHASE_TARGET_PART
            self._build_target_part_menu()
        elif self.ui_phase == PHASE_TARGET_PART:
            target_slot = self.part_candidates[choice_index]
            self.engine.submit_player_command(self.pending_slot, self.pending_target_robot, target_slot)
            self._reset_ui_phase()

    def _reset_ui_phase(self):
        self.ui_phase = None
        self.menu = None
        self.acting_robot = None
        self.pending_slot = None
        self.pending_target_robot = None

    def _build_action_menu(self):
        self.action_options = self.engine.player_action_options(self.acting_robot)
        labels = [o[1] for o in self.action_options]
        flags = [o[2] for o in self.action_options]
        self.menu = Menu(labels, 60, SCREEN_HEIGHT - 150, line_height=30, size=20, enabled_flags=flags)

    def _build_target_robot_menu(self):
        labels = [f"{r.name} (HP {r.total_hp()}/{r.total_max_hp()})" for r in self.target_candidates]
        self.menu = Menu(labels, 60, SCREEN_HEIGHT - 150, line_height=30, size=20)

    def _build_target_part_menu(self):
        target = self.pending_target_robot
        self.part_candidates = [s for s in PART_ORDER if not target.parts[s].broken]
        labels = [f"{SLOT_LABEL_JP[s]} (HP {target.parts[s].current_hp}/{target.parts[s].max_hp})"
                  for s in self.part_candidates]
        self.menu = Menu(labels, 60, SCREEN_HEIGHT - 150, line_height=30, size=20)

    # ------------------------------------------------------------------
    def update(self, dt):
        self.flash_timer += dt
        if self.engine.finished:
            return
        self.engine.update(dt)
        if self.engine.awaiting_command is not None and self.ui_phase is None:
            self.acting_robot = self.engine.awaiting_command
            self.ui_phase = PHASE_ACTION
            self._build_action_menu()

    def _finish_battle(self):
        gd = self.app.game_data
        won = self.engine.result == "win"
        if won:
            gd.money += self.money_reward
            if self.drop:
                gd.add_part(self.drop)
        else:
            gd.current_map = "town"
            gd.player_pos = (15, 10)
        gd.heal_party()
        self.app.states.pop(
            battle_won=won,
            encounter_index=self.encounter["index"],
            is_boss=self.encounter.get("is_boss", False),
        )
        if won and self.encounter.get("is_boss"):
            from src.states.ending_state import EndingState
            self.app.states.replace(EndingState(self.app))
        elif not won:
            from src.states.game_over_state import GameOverState
            self.app.states.push(GameOverState(self.app))

    # ------------------------------------------------------------------
    def draw(self, surface):
        surface.fill((18, 20, 32))
        self._draw_team(surface, self.engine.enemy_team, top=True)
        self._draw_team(surface, self.engine.player_team, top=False)
        self._draw_log(surface)

        if self.ui_phase is not None:
            self._draw_menu(surface)

        if self.engine.finished:
            self._draw_result(surface)

    def _draw_team(self, surface, team, top: bool):
        n = len(team)
        card_w = 280
        gap = 24
        total_w = n * card_w + (n - 1) * gap
        start_x = (SCREEN_WIDTH - total_w) // 2
        y = 16 if top else SCREEN_HEIGHT - 232
        for i, robot in enumerate(team):
            x = start_x + i * (card_w + gap)
            self._draw_robot_card(surface, robot, pygame.Rect(x, y, card_w, 208),
                                   highlight=(robot is self.acting_robot))

    def _draw_robot_card(self, surface, robot, rect, highlight=False):
        border = YELLOW if highlight else PANEL_BORDER
        draw_panel(surface, rect, border=border, border_width=3 if highlight else 2)
        name_color = WHITE if robot.is_functional() else (140, 90, 90)
        title = robot.name + ("【機能停止】" if not robot.is_functional() else "")
        draw_text(surface, title, (rect.x + 10, rect.y + 8), size=18, color=name_color, bold=True)

        y = rect.y + 34
        for slot in PART_ORDER:
            part = robot.parts[slot]
            label = SLOT_LABEL_JP[slot]
            color = (120, 120, 128) if part.broken else WHITE
            draw_text(surface, label, (rect.x + 10, y), size=13, color=color)
            bar_rect = pygame.Rect(rect.x + 60, y + 2, rect.width - 72, 10)
            if part.broken:
                draw_bar(surface, bar_rect, 0, fg_color=(60, 60, 66))
            else:
                draw_bar(surface, bar_rect, part.hp_ratio())
            y += 20

        # action gauge
        gauge_ratio = robot.gauge / GAUGE_MAX
        gauge_label = "チャージ" if robot.acting_slot else "行動ゲージ"
        draw_text(surface, gauge_label, (rect.x + 10, y + 2), size=12, color=CYAN)
        gbar = pygame.Rect(rect.x + 80, y + 4, rect.width - 92, 8)
        if robot.acting_slot:
            action = next((a for a in self.engine.charging if a.actor is robot), None)
            ratio = (action.timer / action.duration) if action else 0
            draw_bar(surface, gbar, ratio, fg_color=ORANGE)
        else:
            draw_bar(surface, gbar, gauge_ratio, fg_color=CYAN)

    def _draw_log(self, surface):
        rect = pygame.Rect(SCREEN_WIDTH - 300, SCREEN_HEIGHT // 2 - 90, 288, 180)
        draw_panel(surface, rect, alpha=210)
        lines = [e.text for e in self.engine.log[-7:]]
        y = rect.y + 8
        for line in lines:
            draw_text(surface, line, (rect.x + 8, y), size=13, color=(220, 220, 225))
            y += 20

    def _draw_menu(self, surface):
        panel = pygame.Rect(40, SCREEN_HEIGHT - 170, 420, 150)
        draw_panel(surface, panel)
        title = {
            PHASE_ACTION: f"{self.acting_robot.name} の行動を選べ",
            PHASE_TARGET_ROBOT: "対象を選べ",
            PHASE_TARGET_PART: "狙う部位を選べ",
        }[self.ui_phase]
        draw_text(surface, title, (panel.x + 12, panel.y + 8), size=16, color=YELLOW)
        self.menu.draw(surface)

    def _draw_result(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surface.blit(overlay, (0, 0))
        won = self.engine.result == "win"
        text = "勝利！" if won else "撤退…"
        color = GREEN if won else RED
        draw_text(surface, text, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60), size=48, color=color,
                  bold=True, align="center")
        if won:
            reward_text = f"報酬: {self.money_reward} G"
            if self.drop:
                from src.data.parts import get_part
                reward_text += f" ＋ 『{get_part(self.drop).name}』を入手！"
            draw_text(surface, reward_text, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), size=20, color=WHITE,
                      align="center")
        else:
            draw_text(surface, "機体は町で修理された。", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), size=20,
                      color=WHITE, align="center")
        draw_text(surface, "Enter/Space/Z で続ける", (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60), size=16,
                  color=(210, 210, 210), align="center")
