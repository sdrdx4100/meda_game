"""Part: a single equippable component (head / right_arm / left_arm / legs)."""

from dataclasses import dataclass, field


@dataclass
class PartDef:
    """Static definition of a part, as found in the parts catalogue."""

    part_id: str
    name: str
    slot: str            # one of SLOT_HEAD / SLOT_RIGHT_ARM / SLOT_LEFT_ARM / SLOT_LEGS
    category: str         # shooting / melee / support (meaningful for arms)
    hp: int                # durability of this part
    power: int = 0          # attack power (arms only)
    accuracy: int = 0       # base hit chance percent (arms only)
    charge: float = 1.0      # charge time multiplier (arms only, lower = faster)
    speed: int = 0           # propulsion speed contribution (legs only)
    evasion: int = 0         # evasion percent contribution (legs only)
    accuracy_bonus: int = 0  # accuracy bonus contribution (head only)
    critical: int = 0        # critical hit chance percent (head only)
    price: int = 0
    description: str = ""


class PartInstance:
    """A runtime part instance tracking current HP / broken state.

    Multiple robots reference distinct PartInstance objects even if they
    share the same PartDef (the player's inventory holds PartDef ids and
    a fresh PartInstance is created whenever a part is equipped onto a
    robot for battle).
    """

    def __init__(self, part_def: PartDef):
        self.part_def = part_def
        self.current_hp = part_def.hp
        self.broken = False

    @property
    def max_hp(self):
        return self.part_def.hp

    def take_damage(self, amount: int) -> int:
        """Apply damage, return actual damage dealt (clamped)."""
        if self.broken:
            return 0
        dealt = min(self.current_hp, amount)
        self.current_hp -= dealt
        if self.current_hp <= 0:
            self.current_hp = 0
            self.broken = True
        return dealt

    def reset(self):
        self.current_hp = self.part_def.hp
        self.broken = False

    def hp_ratio(self) -> float:
        if self.max_hp <= 0:
            return 0.0
        return self.current_hp / self.max_hp
