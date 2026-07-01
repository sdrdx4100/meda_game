"""Robot templates: player starters and enemy encounters."""

from src.core.constants import SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS
from src.data.parts import get_part
from src.entities.robot import Robot


def _parts(head, right_arm, left_arm, legs):
    return {
        SLOT_HEAD: get_part(head),
        SLOT_RIGHT_ARM: get_part(right_arm),
        SLOT_LEFT_ARM: get_part(left_arm),
        SLOT_LEGS: get_part(legs),
    }


def make_player_robot_1() -> Robot:
    return Robot(
        "アーク",
        _parts("head_basic", "arm_gatling", "arm_sword", "legs_biped"),
        medal_name="ブレイブメダル",
    )


def make_player_robot_2() -> Robot:
    return Robot(
        "ルーナ",
        _parts("head_scope", "arm_gatling", "arm_gatling", "legs_wheel"),
        medal_name="スカウトメダル",
    )


# --- Enemy encounter definitions -------------------------------------------
# Each encounter is (encounter_id, display_name, [Robot,...], money_reward, part_drop_id or None)

def _enemy(name, head, right_arm, left_arm, legs, medal="野良メダル"):
    return Robot(name, _parts(head, right_arm, left_arm, legs), medal_name=medal, is_boss=False)


ENCOUNTERS = {
    "field_junk": {
        "name": "ジャンクロボ",
        "builder": lambda: [_enemy("ジャンクロボ", "head_basic", "arm_gatling", "arm_gatling", "legs_biped")],
        "money": 80,
        "drop": None,
    },
    "field_wolf": {
        "name": "ウルフファング",
        "builder": lambda: [_enemy("ウルフファング", "head_scope", "arm_sword", "arm_gatling", "legs_wheel")],
        "money": 130,
        "drop": "arm_shotgun",
    },
    "field_duo": {
        "name": "レイダーズ",
        "builder": lambda: [
            _enemy("レイダーA", "head_basic", "arm_gatling", "arm_sword", "legs_biped"),
            _enemy("レイダーB", "head_basic", "arm_shotgun", "arm_gatling", "legs_wheel"),
        ],
        "money": 220,
        "drop": "legs_wheel",
    },
    "dungeon_driller": {
        "name": "ドリラー",
        "builder": lambda: [_enemy("ドリラー", "head_guard", "arm_hammer", "arm_gatling", "legs_tank")],
        "money": 240,
        "drop": "arm_hammer",
    },
    "dungeon_eagle": {
        "name": "スカウトイーグル",
        "builder": lambda: [_enemy("スカウトイーグル", "head_scope", "arm_rifle", "arm_shotgun", "legs_hover")],
        "money": 280,
        "drop": "legs_hover",
    },
    "dungeon_twins": {
        "name": "ツインレイダーズ",
        "builder": lambda: [
            _enemy("ヘビーレイダー", "head_guard", "arm_hammer", "arm_sword", "legs_tank"),
            _enemy("スナイパーレイダー", "head_scope", "arm_rifle", "arm_gatling", "legs_wheel"),
        ],
        "money": 400,
        "drop": "arm_laser",
    },
    "boss_tyrant": {
        "name": "タイラント",
        "builder": lambda: [_enemy("タイラント", "head_tyrant", "arm_tyrant_claw", "arm_hammer", "legs_tyrant", medal="タイラントメダル")],
        "money": 1000,
        "drop": None,
        "is_boss": True,
    },
}


def build_encounter(encounter_id: str):
    data = ENCOUNTERS[encounter_id]
    robots = data["builder"]()
    for r in robots:
        r.reset_for_battle()
    return robots, data["money"], data.get("drop"), data["name"]
