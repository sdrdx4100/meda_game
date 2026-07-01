import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, YELLOW, GREEN, RED, CYAN,
    SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEGS, SLOT_LABEL_JP,
)
from src.core.state_manager import GameState
from src.data import parts as parts_data
from src.ui.widgets import draw_text, draw_panel, Menu

MODE_MAIN = "main"
MODE_BUY_CATEGORY = "buy_category"
MODE_BUY_LIST = "buy_list"
MODE_SELL_LIST = "sell_list"

CATEGORY_SLOTS = [(SLOT_HEAD, "頭部"), (SLOT_RIGHT_ARM, "腕"), (SLOT_LEGS, "脚部")]


class ShopState(GameState):
    def on_enter(self, **kwargs):
        self.mode = MODE_MAIN
        self.message = ""
        self._build_main_menu()

    def _build_main_menu(self):
        self.mode = MODE_MAIN
        self.menu = Menu(["買う", "売る", "店を出る"], 60, 100, line_height=36, size=22)

    def _build_category_menu(self):
        self.mode = MODE_BUY_CATEGORY
        labels = [c[1] for c in CATEGORY_SLOTS] + ["戻る"]
        self.menu = Menu(labels, 60, 100, line_height=36, size=22)

    def _build_buy_list(self, slot):
        self.mode = MODE_BUY_LIST
        self.current_slot = slot
        self.buy_items = parts_data.shop_listing(slot)
        labels = [f"{p.name}  {p.price}G" for p in self.buy_items] + ["戻る"]
        self.menu = Menu(labels, 60, 100, line_height=30, size=18)

    def _build_sell_list(self):
        self.mode = MODE_SELL_LIST
        gd = self.app.game_data
        self.sell_items = list(gd.inventory)
        labels = []
        for pid in self.sell_items:
            p = parts_data.get_part(pid)
            labels.append(f"{p.name}  売却{p.price // 2}G")
        labels.append("戻る")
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
        if self.mode == MODE_MAIN:
            self.app.states.pop()
        elif self.mode == MODE_BUY_CATEGORY:
            self._build_main_menu()
        elif self.mode in (MODE_BUY_LIST, MODE_SELL_LIST):
            self._build_main_menu() if self.mode == MODE_SELL_LIST else self._build_category_menu()

    def _confirm(self):
        gd = self.app.game_data
        idx = self.menu.index
        if self.mode == MODE_MAIN:
            choice = self.menu.selected()
            if choice == "買う":
                self._build_category_menu()
            elif choice == "売る":
                self._build_sell_list()
            elif choice == "店を出る":
                self.app.states.pop()
        elif self.mode == MODE_BUY_CATEGORY:
            if idx >= len(CATEGORY_SLOTS):
                self._build_main_menu()
            else:
                self._build_buy_list(CATEGORY_SLOTS[idx][0])
        elif self.mode == MODE_BUY_LIST:
            if idx >= len(self.buy_items):
                self._build_category_menu()
                return
            part = self.buy_items[idx]
            if gd.money < part.price:
                self.message = "お金が足りない！"
            else:
                gd.money -= part.price
                gd.add_part(part.part_id)
                self.message = f"『{part.name}』を購入した！"
        elif self.mode == MODE_SELL_LIST:
            if idx >= len(self.sell_items):
                self._build_main_menu()
                return
            pid = self.sell_items[idx]
            part = parts_data.get_part(pid)
            gd.remove_part_from_inventory(pid)
            gd.money += part.price // 2
            self.message = f"『{part.name}』を売却した！"
            self._build_sell_list()

    # ------------------------------------------------------------------
    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((16, 18, 28))
        gd = self.app.game_data
        draw_text(surface, "パーツショップ", (60, 40), size=30, color=YELLOW, bold=True)
        draw_text(surface, f"所持金: {gd.money} G", (SCREEN_WIDTH - 60, 46), size=22, color=WHITE, align="right")

        self.menu.draw(surface)

        if self.mode == MODE_BUY_LIST and self.menu.index < len(self.buy_items):
            self._draw_part_detail(surface, self.buy_items[self.menu.index])
        elif self.mode == MODE_SELL_LIST and self.menu.index < len(self.sell_items):
            self._draw_part_detail(surface, parts_data.get_part(self.sell_items[self.menu.index]))

        if self.message:
            draw_text(surface, self.message, (60, SCREEN_HEIGHT - 50), size=18, color=GREEN)

        draw_text(surface, "Enter:決定  Esc:戻る", (SCREEN_WIDTH - 60, SCREEN_HEIGHT - 34), size=14,
                  color=(200, 200, 200), align="right")

    def _draw_part_detail(self, surface, part):
        rect = pygame.Rect(SCREEN_WIDTH - 380, 100, 320, 260)
        draw_panel(surface, rect)
        y = rect.y + 12
        draw_text(surface, part.name, (rect.x + 12, y), size=20, color=CYAN, bold=True)
        y += 32
        draw_text(surface, f"部位: {SLOT_LABEL_JP[part.slot]}", (rect.x + 12, y), size=15)
        y += 24
        if part.power:
            draw_text(surface, f"威力: {part.power}", (rect.x + 12, y), size=15)
            y += 22
            draw_text(surface, f"命中: {part.accuracy}%", (rect.x + 12, y), size=15)
            y += 22
            draw_text(surface, f"チャージ倍率: {part.charge}", (rect.x + 12, y), size=15)
            y += 22
        if part.speed:
            draw_text(surface, f"速度: {part.speed}", (rect.x + 12, y), size=15)
            y += 22
            draw_text(surface, f"回避: {part.evasion}%", (rect.x + 12, y), size=15)
            y += 22
        if part.accuracy_bonus or part.critical:
            draw_text(surface, f"命中補正: +{part.accuracy_bonus}", (rect.x + 12, y), size=15)
            y += 22
            draw_text(surface, f"会心率: {part.critical}%", (rect.x + 12, y), size=15)
            y += 22
        draw_text(surface, f"耐久: {part.hp}", (rect.x + 12, y), size=15)
        y += 30
        # word-wrap the description roughly
        desc = part.description
        draw_text(surface, desc, (rect.x + 12, y), size=13, color=(210, 210, 215))
