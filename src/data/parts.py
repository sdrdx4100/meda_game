"""Master catalogue of all parts in the game."""

from src.core.constants import (
    SLOT_HEAD, SLOT_RIGHT_ARM, SLOT_LEFT_ARM, SLOT_LEGS,
    CATEGORY_SHOOTING, CATEGORY_MELEE, CATEGORY_SUPPORT,
)
from src.entities.part import PartDef

# NOTE: right_arm / left_arm share the same catalogue of "arm" parts; the
# slot field of an ARM_PARTS entry is a placeholder (SLOT_RIGHT_ARM) and is
# overridden with the correct slot at equip-time. Head/legs are per-slot only.

HEAD_PARTS = [
    PartDef("head_basic", "スタンダードヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=40, accuracy_bonus=5, critical=3, price=0,
            description="バランスの取れた標準的な頭部パーツ。"),
    PartDef("head_scope", "スコープアイヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=35, accuracy_bonus=18, critical=5, price=300,
            description="高性能センサーで命中率を大幅アップ。"),
    PartDef("head_guard", "ガードヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=75, accuracy_bonus=0, critical=0, price=350,
            description="重装甲で耐久力に優れる防御特化頭部。"),
    PartDef("head_berserk", "バーサーカーヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=45, accuracy_bonus=5, critical=22, price=500,
            description="戦闘本能を刺激し会心率が上昇する。"),
    PartDef("head_command", "コマンドヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=55, accuracy_bonus=12, critical=10, price=650,
            description="司令官用ヘッド。命中と会心を両立。"),
    PartDef("head_tyrant", "タイラントヘッド", SLOT_HEAD, CATEGORY_SUPPORT,
            hp=130, accuracy_bonus=16, critical=16, price=0,
            description="伝説の量産機を統べし者が搭載する特別な頭部。"),
]

ARM_PARTS = [
    PartDef("arm_gatling", "ガトリングアーム", SLOT_RIGHT_ARM, CATEGORY_SHOOTING,
            hp=30, power=18, accuracy=78, charge=0.8, price=0,
            description="連射性能に優れた初期装備の射撃武器。"),
    PartDef("arm_shotgun", "ショットガン", SLOT_RIGHT_ARM, CATEGORY_SHOOTING,
            hp=30, power=25, accuracy=82, charge=0.9, price=350,
            description="至近距離で高い命中率を誇る散弾武器。"),
    PartDef("arm_sword", "ソードアーム", SLOT_RIGHT_ARM, CATEGORY_MELEE,
            hp=40, power=30, accuracy=68, charge=1.1, price=250,
            description="切れ味鋭い格闘用ブレード。"),
    PartDef("arm_rifle", "スナイパーライフル", SLOT_RIGHT_ARM, CATEGORY_SHOOTING,
            hp=25, power=36, accuracy=62, charge=1.4, price=450,
            description="長射程・高威力だがチャージが長い狙撃銃。"),
    PartDef("arm_missile", "ミサイルポッド", SLOT_RIGHT_ARM, CATEGORY_SHOOTING,
            hp=35, power=42, accuracy=55, charge=1.6, price=550,
            description="広範囲に大ダメージを与える誘導ミサイル。"),
    PartDef("arm_hammer", "クラッシュハンマー", SLOT_RIGHT_ARM, CATEGORY_MELEE,
            hp=50, power=46, accuracy=52, charge=1.5, price=600,
            description="重量級の一撃で装甲を粉砕するハンマー。"),
    PartDef("arm_laser", "レーザーブレード", SLOT_RIGHT_ARM, CATEGORY_MELEE,
            hp=35, power=39, accuracy=72, charge=1.2, price=700,
            description="高出力レーザー刃。威力と命中を両立した強力な武装。"),
    PartDef("arm_tyrant_claw", "タイラントクロー", SLOT_RIGHT_ARM, CATEGORY_MELEE,
            hp=85, power=56, accuracy=72, charge=1.0, price=0,
            description="量産機を束ねるボスのみが持つ破壊的な鉤爪。"),
]

LEGS_PARTS = [
    PartDef("legs_biped", "スタンダードレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=45, speed=20, evasion=15, price=0,
            description="標準的な二脚移動パーツ。"),
    PartDef("legs_wheel", "ホイールレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=35, speed=34, evasion=20, price=300,
            description="車輪走行で素早い行動が可能。装甲はやや薄い。"),
    PartDef("legs_tank", "キャタピラレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=85, speed=12, evasion=5, price=350,
            description="重装甲のキャタピラ。低速だが非常に頑丈。"),
    PartDef("legs_hover", "ホバーレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=40, speed=28, evasion=32, price=550,
            description="浮遊移動により高い回避性能を発揮する。"),
    PartDef("legs_spider", "スパイダーレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=55, speed=23, evasion=25, price=500,
            description="多脚構造でバランスよく速度と回避を両立。"),
    PartDef("legs_tyrant", "タイラントレッグ", SLOT_LEGS, CATEGORY_SUPPORT,
            hp=110, speed=19, evasion=12, price=0,
            description="ボス専用の重量級脚部。圧倒的な耐久力を誇る。"),
]

ALL_PARTS: list[PartDef] = HEAD_PARTS + ARM_PARTS + LEGS_PARTS
PARTS_BY_ID: dict[str, PartDef] = {p.part_id: p for p in ALL_PARTS}

# ids that cannot be bought/sold in the shop (starter freebies + boss-only)
NON_SHOP_IDS = {
    "head_basic", "arm_gatling", "legs_biped",
    "head_tyrant", "arm_tyrant_claw", "legs_tyrant",
}


def get_part(part_id: str) -> PartDef:
    return PARTS_BY_ID[part_id]


def for_slot(slot: str) -> list[PartDef]:
    if slot == SLOT_HEAD:
        return HEAD_PARTS
    if slot == SLOT_LEGS:
        return LEGS_PARTS
    return ARM_PARTS


def shop_listing(slot: str) -> list[PartDef]:
    return [p for p in for_slot(slot) if p.part_id not in NON_SHOP_IDS]
