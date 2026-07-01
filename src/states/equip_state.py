import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, GREEN, CYAN,
    SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS, PART_SLOTS, SLOT_LABEL_JP,
)
from src.core.state_manager import GameState
from src.data import parts as parts_data
from src.ui.widgets import draw_text, draw_panel, Menu

MODE_ROBOT = "robot"
MODE_SLOT = "slot"
MODE_PART = "part"


def _slot_category(slot):
    if slot in (SLOT_RIGHT_ARM, SLOT_LEFT_ARM):
        return SLOT_RIGHT_ARM
    return slot


class EquipState(GameState):
    def on_enter(self, **kwargs):
        self.message = ""
        self._build_robot_menu()

    def _build_robot_menu(self):
        self.mode = MODE_ROBOT
        gd = self.app.game_data
        labels = [r.name for r in gd.party] + ["戻る"]
        self.menu = Menu(labels, 60, 100, line_height=36, size=22)

    def _build_slot_menu(self, robot):
        self.mode = MODE_SLOT
        self.robot = robot
        labels = []
        for slot in PART_SLOTS:
            cur = robot.part_defs[slot]
            labels.append(f"{SLOT_LABEL_JP[slot]}: {cur.name}")
        labels.append("戻る")
        self.menu = Menu(labels, 60, 100, line_height=32, size=20)

    def _build_part_menu(self, slot):
        self.mode = MODE_PART
        self.slot = slot
        gd = self.app.game_data
        category = _slot_category(slot)
        self.part_choices = [
            parts_data.get_part(pid) for pid in gd.inventory
            if parts_data.get_part(pid).slot == category
        ]
        labels = [f"{p.name}" for p in self.part_choices] + ["戻る"]
        self.menu = Menu(labels, 60, 100, line_height=28, size=18)

    # ------------------------------------------------------------------
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self._back()
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.menu.move(-1)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.menu.move(1)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
            self._confirm()

    def _back(self):
        if self.mode == MODE_ROBOT:
            self.app.states.pop()
        elif self.mode == MODE_SLOT:
            self._build_robot_menu()
        elif self.mode == MODE_PART:
            self._build_slot_menu(self.robot)

    def _confirm(self):
        gd = self.app.game_data
        idx = self.menu.index
        if self.mode == MODE_ROBOT:
            if idx >= len(gd.party):
                self.app.states.pop()
            else:
                self._build_slot_menu(gd.party[idx])
        elif self.mode == MODE_SLOT:
            if idx >= len(PART_SLOTS):
                self._build_robot_menu()
            else:
                self._build_part_menu(PART_SLOTS[idx])
        elif self.mode == MODE_PART:
            if idx >= len(self.part_choices):
                self._build_slot_menu(self.robot)
                return
            part = self.part_choices[idx]
            gd.equip_part(self.robot, self.slot, part.part_id)
            self.message = f"{self.robot.name} に『{part.name}』を装備した！"
            self._build_slot_menu(self.robot)

    # ------------------------------------------------------------------
    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((16, 18, 28))
        draw_text(surface, "装備変更", (60, 40), size=30, color=YELLOW, bold=True)
        self.menu.draw(surface)

        if self.mode == MODE_SLOT:
            self._draw_robot_summary(surface, self.robot)
        elif self.mode == MODE_PART and self.menu.index < len(self.part_choices):
            self._draw_part_detail(surface, self.part_choices[self.menu.index])

        if self.message:
            draw_text(surface, self.message, (60, SCREEN_HEIGHT - 50), size=16, color=GREEN)
        draw_text(surface, "Enter:決定  Esc:戻る", (SCREEN_WIDTH - 60, SCREEN_HEIGHT - 34), size=14,
                  color=(200, 200, 200), align="right")

    def _draw_robot_summary(self, surface, robot):
        rect = pygame.Rect(SCREEN_WIDTH - 380, 100, 320, 200)
        draw_panel(surface, rect)
        y = rect.y + 12
        draw_text(surface, robot.name, (rect.x + 12, y), size=20, color=CYAN, bold=True)
        y += 30
        draw_text(surface, f"速度: {robot.speed}   回避: {robot.evasion}%", (rect.x + 12, y), size=15)
        y += 24
        draw_text(surface, f"命中補正: +{robot.accuracy_bonus}   会心: {robot.critical_chance}%",
                  (rect.x + 12, y), size=15)
        y += 24
        draw_text(surface, f"総耐久: {robot.total_max_hp()}", (rect.x + 12, y), size=15)

    def _draw_part_detail(self, surface, part):
        rect = pygame.Rect(SCREEN_WIDTH - 380, 100, 320, 260)
        draw_panel(surface, rect)
        y = rect.y + 12
        draw_text(surface, part.name, (rect.x + 12, y), size=20, color=CYAN, bold=True)
        y += 32
        if part.power:
            draw_text(surface, f"威力: {part.power}  命中: {part.accuracy}%", (rect.x + 12, y), size=15)
            y += 24
        if part.speed:
            draw_text(surface, f"速度: {part.speed}  回避: {part.evasion}%", (rect.x + 12, y), size=15)
            y += 24
        if part.accuracy_bonus or part.critical:
            draw_text(surface, f"命中補正: +{part.accuracy_bonus}  会心: {part.critical}%", (rect.x + 12, y), size=15)
            y += 24
        draw_text(surface, f"耐久: {part.hp}", (rect.x + 12, y), size=15)
        y += 30
        draw_text(surface, part.description, (rect.x + 12, y), size=13, color=(210, 210, 215))
