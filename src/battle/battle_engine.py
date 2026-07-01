"""Core Medarot-style ATB battle simulation (no rendering).

Flow per robot:
    gauge fills over time (speed-based) -> becomes "ready"
    ready player robots pause the whole battle awaiting a command
    ready enemy robots are decided instantly by simple AI
    once a command/decision is made, the robot enters "charging" for a
    short wind-up, then the attack resolves (hit/miss/damage/breakage)
"""

import random

from src.core.constants import (
    GAUGE_MAX, SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS, PART_SLOTS,
)
from src.entities.robot import Robot

ACTION_GUARD = "guard"

BASE_CHARGE_SECONDS = 1.1
GUARD_EVASION_BONUS = 30
GUARD_DAMAGE_MULT = 0.5


class BattleLogEntry:
    def __init__(self, text: str):
        self.text = text


class PendingAction:
    def __init__(self, actor: Robot, slot: str, target: Robot | None, target_slot: str | None):
        self.actor = actor
        self.slot = slot  # ATTACK_SLOTS entry, or ACTION_GUARD
        self.target = target
        self.target_slot = target_slot
        self.timer = 0.0
        self.duration = self._compute_duration(actor, slot)

    @staticmethod
    def _compute_duration(actor: Robot, slot: str) -> float:
        if slot == ACTION_GUARD:
            return 0.4
        part = actor.parts[slot].part_def
        return max(0.3, BASE_CHARGE_SECONDS * part.charge)


class BattleEngine:
    def __init__(self, player_team: list[Robot], enemy_team: list[Robot]):
        self.player_team = player_team
        self.enemy_team = enemy_team
        for r in player_team + enemy_team:
            r.reset_for_battle()
            r.guard_bonus = 0

        self.ready_queue: list[Robot] = []
        self.charging: list[PendingAction] = []
        self.awaiting_command: Robot | None = None
        self.log: list[BattleLogEntry] = []
        self.finished = False
        self.result = None  # "win" / "lose"
        self._paused_extra = False  # externally forced pause (e.g. victory banner)

    # ------------------------------------------------------------------
    def all_robots(self):
        return self.player_team + self.enemy_team

    def allies_of(self, robot: Robot):
        return self.player_team if robot in self.player_team else self.enemy_team

    def enemies_of(self, robot: Robot):
        return self.enemy_team if robot in self.player_team else self.player_team

    def log_msg(self, text: str):
        self.log.append(BattleLogEntry(text))
        if len(self.log) > 200:
            self.log = self.log[-200:]

    # ------------------------------------------------------------------
    def update(self, dt: float):
        if self.finished or self._paused_extra:
            return

        # advance charging actions regardless of pause-for-command state
        for action in list(self.charging):
            action.timer += dt
            if not action.actor.is_functional():
                self.charging.remove(action)
                continue
            if action.timer >= action.duration:
                self.charging.remove(action)
                self._resolve_action(action)
                if self.finished:
                    return

        if self.awaiting_command is None:
            # advance gauges for robots that are idle (not charging, not queued)
            busy_robots = {a.actor for a in self.charging}
            queued_robots = set(self.ready_queue)
            for robot in self.all_robots():
                if not robot.is_functional():
                    continue
                if robot in busy_robots or robot in queued_robots:
                    continue
                robot.gauge += robot.gauge_speed() * dt
                if robot.gauge >= GAUGE_MAX:
                    robot.gauge = GAUGE_MAX
                    self.ready_queue.append(robot)

            self._process_ready_queue()

    def _process_ready_queue(self):
        while self.ready_queue and self.awaiting_command is None:
            robot = self.ready_queue.pop(0)
            if not robot.is_functional():
                continue
            if robot in self.player_team:
                self.awaiting_command = robot
                return
            else:
                self._ai_decide(robot)

    # ------------------------------------------------------------------
    def _ai_decide(self, robot: Robot):
        slots = robot.usable_attack_slots()
        targets = [r for r in self.enemies_of(robot) if r.is_functional()]
        if not slots or not targets:
            robot.gauge = 0.0
            return
        slot = random.choice(slots)
        target = random.choice(targets)
        available_parts = [s for s in PART_SLOTS if not target.parts[s].broken]
        target_slot = random.choice(available_parts)
        self._begin_action(robot, slot, target, target_slot)

    def submit_player_command(self, slot: str, target: Robot | None = None, target_slot: str | None = None):
        """Called by the UI layer once the player has chosen a command for
        `self.awaiting_command`."""
        robot = self.awaiting_command
        if robot is None:
            return
        self.awaiting_command = None
        self._begin_action(robot, slot, target, target_slot)

    def _begin_action(self, robot: Robot, slot: str, target, target_slot):
        robot.gauge = 0.0
        action = PendingAction(robot, slot, target, target_slot)
        self.charging.append(action)
        robot.acting_slot = slot
        if slot == ACTION_GUARD:
            self.log_msg(f"{robot.name} は防御姿勢を取った。")
        else:
            part_name = robot.parts[slot].part_def.name
            self.log_msg(f"{robot.name} は『{part_name}』の使用を開始した！")

    # ------------------------------------------------------------------
    def _resolve_action(self, action: PendingAction):
        actor = action.actor
        actor.acting_slot = None

        if action.slot == ACTION_GUARD:
            actor.guard_bonus = GUARD_EVASION_BONUS
            self.log_msg(f"{actor.name} はガードして防御を固めた。")
            return

        actor.guard_bonus = getattr(actor, "guard_bonus", 0)

        target = action.target
        target_slot = action.target_slot
        if target is None or not target.is_functional():
            # retarget to any functional enemy
            candidates = [r for r in self.enemies_of(actor) if r.is_functional()]
            if not candidates:
                self._check_battle_end()
                return
            target = random.choice(candidates)
            available = [s for s in PART_SLOTS if not target.parts[s].broken]
            target_slot = random.choice(available)

        if target.parts[target_slot].broken:
            available = [s for s in PART_SLOTS if not target.parts[s].broken]
            if not available:
                self._check_battle_end()
                return
            target_slot = random.choice(available)

        part = actor.parts[action.slot].part_def
        accuracy = part.accuracy + actor.accuracy_bonus
        evasion = target.evasion + getattr(target, "guard_bonus", 0)
        hit_chance = max(5, min(95, accuracy - evasion))
        roll = random.randint(1, 100)

        if roll > hit_chance:
            self.log_msg(f"{actor.name} の攻撃は {target.name} に外れた！")
        else:
            crit_roll = random.randint(1, 100)
            is_crit = crit_roll <= actor.critical_chance
            dmg = part.power + random.randint(-3, 3)
            if is_crit:
                dmg = int(dmg * 1.5)
            if getattr(target, "guard_bonus", 0) > 0:
                dmg = int(dmg * GUARD_DAMAGE_MULT)
            dmg = max(1, dmg)

            part_inst = target.parts[target_slot]
            dealt = part_inst.take_damage(dmg)
            crit_txt = "会心の一撃！ " if is_crit else ""
            from src.core.constants import SLOT_LABEL_JP
            slot_label = SLOT_LABEL_JP[target_slot]
            self.log_msg(
                f"{crit_txt}{actor.name} の攻撃が {target.name} の{slot_label}に命中！ {dealt} ダメージ！"
            )
            if part_inst.broken:
                self.log_msg(f"{target.name} の{slot_label}が破壊された！")
            target.check_function_stop()
            if target.functions_stopped:
                self.log_msg(f"{target.name} は機能停止した！")

        # guard bonus only protects against one incoming resolution window;
        # clear it once this actor has taken its turn's worth of risk
        target.guard_bonus = 0
        self._check_battle_end()

    def _check_battle_end(self):
        if self.finished:
            return
        if not any(r.is_functional() for r in self.player_team):
            self.finished = True
            self.result = "lose"
            self.log_msg("自軍は全機、機能停止した…")
        elif not any(r.is_functional() for r in self.enemy_team):
            self.finished = True
            self.result = "win"
            self.log_msg("敵は全機、機能停止した！ 勝利！")

    # ------------------------------------------------------------------
    def player_action_options(self, robot: Robot):
        """Returns list of (slot, label, usable:bool) for the command menu."""
        options = []
        for slot in (SLOT_RIGHT_ARM, SLOT_LEFT_ARM):
            part = robot.parts[slot]
            label = part.part_def.name
            options.append((slot, label, not part.broken))
        options.append((ACTION_GUARD, "ガード", True))
        return options
