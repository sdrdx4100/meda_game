"""Central mutable game/player state shared across all states."""

from src.core.constants import PART_SLOTS
from src.data.parts import get_part
from src.data.robots import make_player_robot_1, make_player_robot_2
from src.entities.robot import Robot


STARTER_INVENTORY = ["arm_gatling", "legs_biped", "head_basic"]


class GameData:
    def __init__(self):
        self.money = 300
        self.party: list[Robot] = [make_player_robot_1(), make_player_robot_2()]
        self.inventory: list[str] = list(STARTER_INVENTORY)
        self.current_map = "town"
        self.player_pos = (15, 10)
        self.flags = {"boss_defeated": False, "intro_seen": False}
        self.last_encounter_target = None  # (map_id, index) currently in battle, for removal on win

    # --- inventory / equip -------------------------------------------------
    def add_part(self, part_id: str):
        self.inventory.append(part_id)

    def remove_part_from_inventory(self, part_id: str) -> bool:
        if part_id in self.inventory:
            self.inventory.remove(part_id)
            return True
        return False

    def equip_part(self, robot: Robot, slot: str, new_part_id: str):
        """Swap a robot's part in `slot` with `new_part_id` from inventory."""
        old_def = robot.part_defs.get(slot)
        new_def = get_part(new_part_id)
        if not self.remove_part_from_inventory(new_part_id):
            return False
        if old_def is not None:
            self.add_part(old_def.part_id)
        from src.entities.part import PartInstance
        robot.part_defs[slot] = new_def
        robot.parts[slot] = PartInstance(new_def)
        return True

    def heal_party(self):
        for robot in self.party:
            robot.reset_for_battle()

    def is_party_functional(self) -> bool:
        return any(r.is_functional() for r in self.party)

    # --- serialization -------------------------------------------------
    def to_dict(self):
        return {
            "money": self.money,
            "party": [r.to_dict() for r in self.party],
            "inventory": list(self.inventory),
            "current_map": self.current_map,
            "player_pos": list(self.player_pos),
            "flags": dict(self.flags),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "GameData":
        gd = cls()
        gd.money = data.get("money", 300)
        gd.inventory = list(data.get("inventory", STARTER_INVENTORY))
        gd.current_map = data.get("current_map", "town")
        gd.player_pos = tuple(data.get("player_pos", (15, 10)))
        gd.flags = data.get("flags", {"boss_defeated": False, "intro_seen": False})

        party_data = data.get("party")
        if party_data:
            robots = []
            for rd in party_data:
                parts = {}
                for slot in PART_SLOTS:
                    part_id = rd["parts"].get(slot)
                    if part_id:
                        parts[slot] = get_part(part_id)
                robot = Robot(rd["name"], parts, rd.get("medal_name", "標準メダル"))
                robot.level = rd.get("level", 1)
                robot.exp = rd.get("exp", 0)
                robot.reset_for_battle()
                robots.append(robot)
            gd.party = robots
        return gd
