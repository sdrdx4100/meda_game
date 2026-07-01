"""Overworld map definitions.

Each map is a rectangular grid of tile characters plus lists of NPCs,
warps and enemy encounters placed at tile coordinates. Grids are built
programmatically (rather than hand-typed ASCII) so dimensions can never
drift out of sync.

Tile legend:
    '#' wall / blocked          '.' plain floor (walkable)
    ',' grass (walkable)        '~' water (blocked)
    'B' building wall (blocked) 'D' door / warp marker (walkable)
"""

MAP_W = 30
MAP_H = 20


def _blank_grid(fill="."):
    return [[fill for _ in range(MAP_W)] for _ in range(MAP_H)]


def _border(grid, ch="#"):
    for x in range(MAP_W):
        grid[0][x] = ch
        grid[MAP_H - 1][x] = ch
    for y in range(MAP_H):
        grid[y][0] = ch
        grid[y][MAP_W - 1] = ch


def _rect(grid, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            grid[y][x] = ch


def _grid_to_rows(grid):
    return ["".join(row) for row in grid]


TILE_WALKABLE = {"#": False, ".": True, ",": True, "~": False, "B": False, "D": True}
TILE_COLOR = {
    "#": (60, 62, 74),
    ".": (46, 48, 60),
    ",": (40, 92, 54),
    "~": (34, 78, 130),
    "B": (92, 70, 46),
    "D": (150, 130, 60),
}


# ----------------------------------------------------------------------
# TOWN
# ----------------------------------------------------------------------
def _build_town():
    g = _blank_grid(".")
    _border(g)
    # shop building block
    _rect(g, 3, 3, 9, 7, "B")
    g[7][6] = "."  # shop door (floor tile the shop NPC stands just outside)
    # garage building block (player home)
    _rect(g, 20, 3, 26, 7, "B")
    g[7][23] = "."
    # decorative pond
    _rect(g, 12, 13, 16, 15, "~")
    # exit south to field map
    g[18][15] = "D"
    g[18][14] = "D"
    return _grid_to_rows(g)


TOWN = {
    "id": "town",
    "name": "ガレージタウン",
    "grid": _build_town(),
    "player_start": (15, 10),
    "npcs": [
        {
            "x": 6, "y": 8, "name": "パーツ商人ゴロー", "color": (230, 180, 60),
            "shop": True,
            "dialogue": ["いらっしゃい！ここではパーツの売買ができるよ。", "強いパーツで愛機を鍛えてくれ！"],
        },
        {
            "x": 23, "y": 8, "name": "整備士メイ", "color": (200, 100, 180),
            "equip": True,
            "dialogue": ["ここでロボの装備を組み替えられるわ。", "パーツの相性をよく考えてね。"],
        },
        {
            "x": 15, "y": 6, "name": "師匠カイ", "color": (100, 180, 230),
            "dialogue": [
                "よく来たな、新人パイロット。",
                "お前の相棒『アーク』と『ルーナ』を託す。",
                "頭部が壊れるか、両腕と脚部が全て壊れると"
                "機能停止だ。部位を狙って戦え。",
                "南に進めば平原に出る。まずは腕試しといこう。",
            ],
        },
    ],
    "warps": [
        {"x": 14, "y": 18, "target": "field", "spawn": (15, 2)},
        {"x": 15, "y": 18, "target": "field", "spawn": (15, 2)},
    ],
    "encounters": [],
}


# ----------------------------------------------------------------------
# FIELD
# ----------------------------------------------------------------------
def _build_field():
    g = _blank_grid(",")
    _border(g)
    _rect(g, 2, 9, 6, 11, "~")
    _rect(g, 22, 5, 26, 8, "~")
    # north exit back to town
    g[1][14] = "D"
    g[1][15] = "D"
    # south exit to dungeon
    g[18][15] = "D"
    g[18][16] = "D"
    return _grid_to_rows(g)


FIELD = {
    "id": "field",
    "name": "静かな平原",
    "grid": _build_field(),
    "player_start": (15, 3),
    "npcs": [],
    "warps": [
        {"x": 14, "y": 1, "target": "town", "spawn": (15, 17)},
        {"x": 15, "y": 1, "target": "town", "spawn": (15, 17)},
        {"x": 15, "y": 18, "target": "dungeon", "spawn": (15, 2)},
        {"x": 16, "y": 18, "target": "dungeon", "spawn": (15, 2)},
    ],
    "encounters": [
        {"x": 10, "y": 8, "encounter_id": "field_junk", "respawn": True},
        {"x": 20, "y": 12, "encounter_id": "field_wolf", "respawn": True},
        {"x": 15, "y": 15, "encounter_id": "field_duo", "respawn": True},
    ],
}


# ----------------------------------------------------------------------
# DUNGEON
# ----------------------------------------------------------------------
def _build_dungeon():
    g = _blank_grid(".")
    _border(g)
    _rect(g, 8, 8, 21, 12, "#")
    _rect(g, 9, 9, 20, 11, ".")
    _rect(g, 14, 6, 15, 9, ".")
    _rect(g, 14, 11, 15, 14, ".")
    g[1][15] = "D"
    g[1][14] = "D"
    # boss chamber gate at the south end
    g[18][15] = "D"
    return _grid_to_rows(g)


DUNGEON = {
    "id": "dungeon",
    "name": "廃棄工場跡",
    "grid": _build_dungeon(),
    "player_start": (15, 3),
    "npcs": [],
    "warps": [
        {"x": 14, "y": 1, "target": "field", "spawn": (15, 17)},
        {"x": 15, "y": 1, "target": "field", "spawn": (15, 17)},
        {"x": 15, "y": 18, "target": "boss_room", "spawn": (15, 15)},
    ],
    "encounters": [
        {"x": 15, "y": 5, "encounter_id": "dungeon_driller", "respawn": True},
        {"x": 11, "y": 10, "encounter_id": "dungeon_eagle", "respawn": True},
        {"x": 19, "y": 10, "encounter_id": "dungeon_twins", "respawn": True},
    ],
}


# ----------------------------------------------------------------------
# BOSS ROOM
# ----------------------------------------------------------------------
def _build_boss_room():
    g = _blank_grid(".")
    _border(g)
    g[18][15] = "D"
    return _grid_to_rows(g)


BOSS_ROOM = {
    "id": "boss_room",
    "name": "コアチャンバー",
    "grid": _build_boss_room(),
    "player_start": (15, 16),
    "npcs": [],
    "warps": [
        {"x": 15, "y": 18, "target": "dungeon", "spawn": (15, 17)},
    ],
    "encounters": [
        {"x": 15, "y": 6, "encounter_id": "boss_tyrant", "respawn": False, "is_boss": True},
    ],
}


MAPS = {
    "town": TOWN,
    "field": FIELD,
    "dungeon": DUNGEON,
    "boss_room": BOSS_ROOM,
}
