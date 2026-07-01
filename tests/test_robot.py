import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.constants import SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS
from src.data.robots import make_player_robot_1


def fresh_robot():
    r = make_player_robot_1()
    r.reset_for_battle()
    return r


def test_robot_starts_functional():
    r = fresh_robot()
    assert r.is_functional()
    assert not r.functions_stopped


def test_head_destruction_causes_function_stop():
    r = fresh_robot()
    head = r.parts[SLOT_HEAD]
    head.take_damage(head.max_hp)
    assert head.broken
    assert not r.is_functional()
    assert r.check_function_stop()


def test_both_arms_and_legs_destroyed_causes_function_stop():
    r = fresh_robot()
    for slot in (SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS):
        part = r.parts[slot]
        part.take_damage(part.max_hp)
    assert not r.is_functional()
    # head is still intact, but the robot can neither move nor fight
    assert not r.parts[SLOT_HEAD].broken


def test_one_broken_limb_does_not_stop_functions():
    r = fresh_robot()
    r.parts[SLOT_RIGHT_ARM].take_damage(r.parts[SLOT_RIGHT_ARM].max_hp)
    assert r.is_functional()


def test_broken_legs_zero_speed_and_evasion():
    r = fresh_robot()
    assert r.speed > 1
    r.parts[SLOT_LEGS].take_damage(r.parts[SLOT_LEGS].max_hp)
    assert r.speed == 1
    assert r.evasion == 0


def test_usable_attack_slots_excludes_broken_arms():
    r = fresh_robot()
    assert set(r.usable_attack_slots()) == {SLOT_RIGHT_ARM, SLOT_LEFT_ARM}
    r.parts[SLOT_LEFT_ARM].take_damage(r.parts[SLOT_LEFT_ARM].max_hp)
    assert r.usable_attack_slots() == [SLOT_RIGHT_ARM]


def test_take_damage_clamps_and_reports_actual_dealt():
    r = fresh_robot()
    head = r.parts[SLOT_HEAD]
    dealt = head.take_damage(head.max_hp + 999)
    assert dealt == head.max_hp
    assert head.current_hp == 0
    assert head.broken


def test_reset_for_battle_restores_hp_and_state():
    r = fresh_robot()
    r.parts[SLOT_HEAD].take_damage(9999)
    r.functions_stopped = True
    r.reset_for_battle()
    assert r.is_functional()
    assert all(not p.broken for p in r.parts.values())
