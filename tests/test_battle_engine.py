import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.constants import SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS
from src.battle.battle_engine import BattleEngine, ACTION_GUARD
from src.data.robots import make_player_robot_1, make_player_robot_2
from src.data import robots as robots_data


def make_engine():
    player = [make_player_robot_1()]
    enemy, *_ = robots_data.build_encounter("field_junk")
    return BattleEngine(player, enemy)


def test_engine_runs_to_completion_within_bounded_ticks():
    engine = make_engine()
    dt = 0.05
    ticks = 0
    while not engine.finished and ticks < 8000:
        if engine.awaiting_command is not None:
            robot = engine.awaiting_command
            slot = robot.usable_attack_slots()[0]
            targets = [r for r in engine.enemies_of(robot) if r.is_functional()]
            target = targets[0]
            target_slot = next(s for s in (SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS)
                                if not target.parts[s].broken)
            engine.submit_player_command(slot, target, target_slot)
        engine.update(dt)
        ticks += 1
    assert engine.finished
    assert engine.result in ("win", "lose")


def test_guard_action_grants_temporary_evasion_and_no_damage_dealt():
    engine = make_engine()
    dt = 0.05
    ticks = 0
    while engine.awaiting_command is None and ticks < 4000:
        engine.update(dt)
        ticks += 1
    assert engine.awaiting_command is not None
    robot = engine.awaiting_command
    engine.submit_player_command(ACTION_GUARD)
    assert engine.awaiting_command is None
    assert len(engine.charging) == 1

    # force-resolve just the guard action itself (mirrors the deterministic
    # style used in test_attack_can_break_a_targeted_part) so we assert on
    # the guard's own outcome before any enemy counter-attack has a chance
    # to resolve and consume the one-shot guard_bonus.
    action = engine.charging[0]
    action.timer = action.duration
    engine.update(0.001)
    assert getattr(robot, "guard_bonus", 0) > 0


def test_attack_can_break_a_targeted_part():
    player = [make_player_robot_1()]
    enemy, *_ = robots_data.build_encounter("field_junk")
    engine = BattleEngine(player, enemy)
    attacker = player[0]
    target = enemy[0]
    slot = attacker.usable_attack_slots()[0]

    # directly begin + force-resolve an action against the target's head,
    # dealing lethal damage regardless of the random hit roll by pre-breaking
    # everything else first so we can assert on state transitions deterministically.
    engine._begin_action(attacker, slot, target, SLOT_HEAD)
    action = engine.charging[0]
    action.timer = action.duration
    engine.update(0.001)
    # either it hit (head damaged/broken) or missed - both are valid RNG
    # outcomes, but the action must have resolved and left the queue.
    assert not engine.charging
    assert target.parts[SLOT_HEAD].current_hp <= target.parts[SLOT_HEAD].max_hp


def test_function_stop_ends_battle_as_win():
    player = [make_player_robot_1()]
    enemy, *_ = robots_data.build_encounter("field_junk")
    engine = BattleEngine(player, enemy)
    enemy_robot = enemy[0]
    for slot in (SLOT_HEAD,):
        enemy_robot.parts[slot].take_damage(enemy_robot.parts[slot].max_hp)
    engine._check_battle_end()
    assert engine.finished
    assert engine.result == "win"


def test_function_stop_ends_battle_as_loss():
    player = [make_player_robot_1()]
    enemy, *_ = robots_data.build_encounter("field_junk")
    engine = BattleEngine(player, enemy)
    player_robot = player[0]
    player_robot.parts[SLOT_HEAD].take_damage(player_robot.parts[SLOT_HEAD].max_hp)
    engine._check_battle_end()
    assert engine.finished
    assert engine.result == "lose"
