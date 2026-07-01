"""Robot (medarot-style fighting machine) composed of 4 parts."""

from src.core.constants import (
    SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS,
    ATTACK_SLOTS, GAUGE_MAX, BASE_GAUGE_SPEED,
)
from src.entities.part import PartInstance


class Robot:
    """A fighting robot with 4 parts, used both by the player's party and enemies."""

    def __init__(self, name: str, parts: dict, medal_name: str = "標準メダル", is_boss: bool = False):
        """parts: dict of slot -> PartDef"""
        self.name = name
        self.medal_name = medal_name
        self.is_boss = is_boss
        self.part_defs = dict(parts)
        self.parts: dict[str, PartInstance] = {
            slot: PartInstance(part_def) for slot, part_def in parts.items()
        }
        # battle runtime state
        self.gauge = 0.0
        self.charge = 0.0
        self.acting_slot = None  # slot currently charging an attack
        self.charge_target = None
        self.functions_stopped = False
        self.level = 1
        self.exp = 0

    # --- derived stats -------------------------------------------------
    @property
    def speed(self) -> int:
        legs = self.parts[SLOT_LEGS]
        if legs.broken:
            return 1
        return max(1, legs.part_def.speed)

    @property
    def evasion(self) -> int:
        legs = self.parts[SLOT_LEGS]
        if legs.broken:
            return 0
        return legs.part_def.evasion

    @property
    def accuracy_bonus(self) -> int:
        head = self.parts[SLOT_HEAD]
        if head.broken:
            return 0
        return head.part_def.accuracy_bonus

    @property
    def critical_chance(self) -> int:
        head = self.parts[SLOT_HEAD]
        if head.broken:
            return 0
        return head.part_def.critical

    def gauge_speed(self) -> float:
        return BASE_GAUGE_SPEED * (0.5 + self.speed / 50.0)

    # --- status ----------------------------------------------------------
    def usable_attack_slots(self):
        return [s for s in ATTACK_SLOTS if not self.parts[s].broken]

    def is_functional(self) -> bool:
        """False if this robot has been defeated (function stop)."""
        if self.functions_stopped:
            return False
        if self.parts[SLOT_HEAD].broken:
            return False
        # dead if both arms AND legs are broken (can neither fight nor move)
        if (self.parts[SLOT_RIGHT_ARM].broken and self.parts[SLOT_LEFT_ARM].broken
                and self.parts[SLOT_LEGS].broken):
            return False
        return True

    def check_function_stop(self) -> bool:
        if not self.functions_stopped and not self.is_functional():
            self.functions_stopped = True
        return self.functions_stopped

    def total_hp(self) -> int:
        return sum(p.current_hp for p in self.parts.values())

    def total_max_hp(self) -> int:
        return sum(p.max_hp for p in self.parts.values())

    def reset_for_battle(self):
        for p in self.parts.values():
            p.reset()
        self.gauge = 0.0
        self.charge = 0.0
        self.acting_slot = None
        self.charge_target = None
        self.functions_stopped = False

    def clone(self) -> "Robot":
        r = Robot(self.name, self.part_defs, self.medal_name, self.is_boss)
        r.level = self.level
        r.exp = self.exp
        return r

    def to_dict(self):
        return {
            "name": self.name,
            "medal_name": self.medal_name,
            "level": self.level,
            "exp": self.exp,
            "parts": {slot: pd.part_id for slot, pd in self.part_defs.items()},
        }
