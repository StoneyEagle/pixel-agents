#!/usr/bin/env python3
"""
Generate a custom office layout for Pixel Agents.

This is an EXAMPLE layout generator — edit SEAT_OWNERS below to assign
your own agent names to seats, or remove all owners for unassigned seating.

Names must match the displayName in your .claude/agents/*.md files
or the ownerName/mainAgentName in .claude/pixel-agent.json.
"""
import json
import os

# ============================================
# SEAT OWNERS — edit these to match your team
# Set a value to None to leave the seat unassigned.
# ============================================
SEAT_OWNERS = {
    # Owner's office (top-left room)
    "owner_desk":       None,  # e.g. "Stoney" — the human's desk chair
    "owner_office":     None,  # e.g. "Stoney" — all other chairs in owner's office

    # Room A (left, small office)
    "room_a_lead":      None,  # e.g. "Arc" — lead seat

    # Room B (left, large team room)
    "room_b_seat_1":    None,  # e.g. "Trace"
    "room_b_seat_2":    None,  # e.g. "Sharp"
    "room_b_seat_3":    None,  # e.g. "Flux"
    "room_b_seat_4":    None,  # e.g. "Wren"
    "room_b_seat_5":    None,  # e.g. "Proof"
    "room_b_seat_6":    None,  # e.g. "Tally"

    # Room 1 (right, top)
    "room_1_seat_1":    None,  # e.g. "Voss"
    "room_1_seat_2":    None,  # e.g. "Vue Vera"
    "room_1_seat_3":    None,  # e.g. "Litmus"
    "room_1_seat_4":    None,  # e.g. "Slate"

    # Room 2 (right, middle)
    "room_2_seat_1":    None,  # e.g. "Bastion"
    "room_2_seat_2":    None,  # e.g. "Meridian"
    "room_2_seat_3":    None,  # e.g. "Shard"

    # Room 3 (right, bottom)
    "room_3_seat_1":    None,  # e.g. "Vesper"
    "room_3_seat_2":    None,  # e.g. "Muse"
    "room_3_seat_3":    None,  # e.g. "Kova"
    "room_3_seat_4":    None,  # e.g. "Dex"
}

def seat(key):
    """Look up a seat owner by key. Returns None if unassigned."""
    return SEAT_OWNERS.get(key)

# Load overrides from a JSON config file if provided as CLI arg or found alongside this script
import sys
_config_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "seat-owners.json")
if os.path.exists(_config_path):
    try:
        with open(_config_path) as _f:
            _data = json.load(_f)
        SEAT_OWNERS.update(_data)
        print(f"Loaded seat owners from {_config_path}")
    except (json.JSONDecodeError, ValueError):
        print(f"Warning: Could not parse {_config_path}, using defaults")

cols = 36
rows = 32
W = 0; F = 2; F2 = 4; V = 8
tiles = [V] * (cols * rows)

WALL_CLR = {"h": 214, "s": 30, "b": -100, "c": -55}
WOOD_CLR = {"h": 28, "s": 55, "b": -60, "c": -42}
CARPET_CLR = {"h": 205, "s": 30, "b": -15, "c": 5}
KITCHEN_CLR = {"h": 35, "s": 20, "b": 20, "c": 10}

def s(r, c, t):
    if 0 <= r < rows and 0 <= c < cols:
        tiles[r * cols + c] = t

def fill(r1, c1, r2, c2, t):
    for r in range(r1, r2+1):
        for c in range(c1, c2+1):
            s(r, c, t)

def walls(r1, c1, r2, c2):
    for c in range(c1, c2+1):
        s(r1, c, W); s(r2, c, W)
    for r in range(r1, r2+1):
        s(r, c1, W); s(r, c2, W)

# ============================================
# ROOMS — scaled down
# Stoney: 16w x 9h interior → rows 0-10, cols 0-17
# Kitchen: 16w x 5h interior → rows 0-6, cols 18-35
# Left A: 7w x 7h interior → rows 10-18, cols 0-8
# Left B: 7w x 12h interior → rows 18-31, cols 0-8
# Right 1: 11w x 7h interior → rows 6-14, cols 24-35
# Right 2: 11w x 8h interior → rows 14-23, cols 24-35
# Right 3: 11w x 8h interior → rows 23-31, cols 24-35
# Lounge: center carpet
# ============================================

def build_stoney_office():
    """Stoney's CEO office."""
    walls(0, 0, 10, 17)
    fill(1, 1, 9, 16, F)
    s(10, 15, F2); s(10, 16, F2)

def build_kitchen():
    """Kitchen / break room."""
    walls(0, 18, 6, 35)
    fill(1, 19, 5, 34, F2)
    s(6, 20, F2); s(6, 21, F2)
    s(6, 23, W)

def build_left_room_a():
    """Left room A."""
    walls(10, 0, 18, 8)
    fill(11, 1, 17, 7, F)
    s(16, 8, F2); s(17, 8, F2)

def build_left_room_b():
    """Left room B."""
    walls(18, 0, 31, 8)
    fill(19, 1, 30, 7, F)
    s(20, 8, F2); s(21, 8, F2)

def build_right_room_1():
    """Right room 1."""
    walls(6, 24, 14, 35)
    fill(7, 25, 13, 34, F)
    s(12, 24, F2); s(13, 24, F2)

def build_right_room_2():
    """Right room 2."""
    walls(14, 24, 23, 35)
    fill(15, 25, 22, 34, F)
    s(21, 24, F2); s(22, 24, F2)

def build_right_room_3():
    """Right room 3."""
    walls(23, 24, 31, 35)
    fill(24, 25, 30, 34, F)
    s(25, 24, F2); s(26, 24, F2)

# ============================================
# BUILD
# ============================================

walls(0, 0, 31, 35)
fill(1, 1, 30, 34, F2)

build_stoney_office()
build_kitchen()
build_left_room_a()
build_left_room_b()
build_right_room_1()
build_right_room_2()
build_right_room_3()

# ============================================
# TILE COLORS
# ============================================
tile_colors = []
for i, t in enumerate(tiles):
    r = i // cols
    c = i % cols
    if t == V:
        tile_colors.append(None)
    elif t == W:
        tile_colors.append(WALL_CLR)
    elif t == F:
        tile_colors.append(WOOD_CLR)
    elif t == F2:
        if r <= 6 and c >= 18:
            tile_colors.append(KITCHEN_CLR)
        else:
            tile_colors.append(CARPET_CLR)
    else:
        tile_colors.append(WOOD_CLR)

# ============================================
# FURNITURE
# ============================================
import random
import string

furniture = []
_uid_counter = [0]
def add(t, c, r, owner=None):
    _uid_counter[0] += 1
    uid = f"f-gen-{_uid_counter[0]}-{''.join(random.choices(string.ascii_lowercase, k=4))}"
    item = {"type": t, "col": c, "row": r, "uid": uid}
    if owner:
        item["owner"] = owner
    furniture.append(item)

def workstation(col, row):
    add("DESK_FRONT", col, row)
    add("PC_FRONT_OFF", col+1, row)
    add("WOODEN_CHAIR_FRONT", col+1, row+1)

def decorate_stoney():
    """Interior: cols 1-16, rows 1-9. Door: row 10, cols 15-16."""
    # Lounge corner — top left
    add("PLANT", 1, 0)
    add("SOFA_SIDE", 1, 2)
    add("SOFA_FRONT", 2, 1)
    add("COFFEE_TABLE", 2, 2)
    # L-shaped desk
    add("DESK_FRONT", 12, 2)
    add("SMALL_TABLE_SIDE", 12, 0)
    add("PC_FRONT_OFF", 12, 0)
    # Owner's desk chair — MUST come first so owner character sits here
    add("CUSHIONED_CHAIR_FRONT", 13, 1, owner=seat("owner_desk"))
    # Conference table row
    add("TABLE_FRONT", 3, 5)
    add("TABLE_FRONT", 6, 5)
    add("TABLE_FRONT", 9, 5)
    add("TABLE_FRONT", 12, 5)
    # Conference table — owner's office (reserved by default)
    for c in [14, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]:
        add("CUSHIONED_CHAIR_FRONT", c, 5, owner=seat("owner_office"))
    # Owner's lounge seats
    add("CUSHIONED_CHAIR_SIDE", 2, 7, owner=seat("owner_office"))
    add("CUSHIONED_CHAIR_SIDE", 11, 2, owner=seat("owner_office"))
    add("CUSHIONED_CHAIR_SIDE", 11, 1, owner=seat("owner_office"))
    # Decor
    add("PLANT_2", 7, 10)
    add("CLOCK", 4, 9)
    add("CLOCK", 17, 9)
    add("DOUBLE_BOOKSHELF", 5, 9)
    add("DOUBLE_BOOKSHELF", 2, 9)
    add("LARGE_PAINTING", 11, 9)
    add("HANGING_PLANT", 10, 9)
    add("HANGING_PLANT", 13, 9)
    add("CACTUS", 1, 8)
    add("PLANT_2", 4, 0)
    add("PLANT_2", 1, 3)
    add("CUSHIONED_BENCH", 11, 3)
    add("CACTUS", 14, 10)

def decorate_kitchen():
    """Interior: cols 19-34, rows 1-5. Door: row 6, cols 20-21."""
    # Workstations at the bottom
    add("DESK_FRONT", 26, 6)
    add("PC_FRONT_OFF", 27, 6)
    add("DESK_FRONT", 31, 6)
    add("PC_FRONT_OFF", 32, 6)
    # Counter along north wall
    add("SMALL_TABLE_FRONT", 33, 0)
    add("SMALL_TABLE_FRONT", 31, 0)
    add("SMALL_TABLE_FRONT", 29, 0)
    add("SMALL_TABLE_FRONT", 27, 0)
    # Side tables
    add("SMALL_TABLE_SIDE", 29, 3)
    add("SMALL_TABLE_SIDE", 33, 3)
    # Eating area
    add("TABLE_FRONT", 20, 0)
    add("WOODEN_CHAIR_SIDE", 19, 0)
    add("WOODEN_CHAIR_SIDE", 19, 1)
    add("WOODEN_CHAIR_SIDE", 19, 2)
    add("WOODEN_CHAIR_SIDE", 28, 3)
    add("WOODEN_CHAIR_SIDE", 28, 4)
    add("WOODEN_CHAIR_SIDE", 32, 3)
    add("WOODEN_CHAIR_FRONT", 29, 2)
    add("WOODEN_CHAIR_FRONT", 33, 2)
    # Coffees
    add("COFFEE", 29, 4)
    add("COFFEE", 20, 1)
    add("COFFEE", 20, 2)
    add("COFFEE", 20, 3)
    add("COFFEE", 33, 4)
    add("COFFEE", 27, 1)
    add("COFFEE", 28, 1)
    add("COFFEE", 29, 1)
    # Decor
    add("PLANT_2", 25, 6)
    add("PLANT_2", 34, 6)
    add("CLOCK", 30, 5)
    add("HANGING_PLANT", 34, 5)
    add("HANGING_PLANT", 25, 5)
    add("DOUBLE_BOOKSHELF", 31, 5)
    add("SMALL_PAINTING_2", 26, 5)
    add("CACTUS", 29, 6)
    add("PLANT", 26, 0)
    add("PLANT", 34, 3)
    add("PLANT", 19, 4)

def decorate_left_a():
    """Interior: cols 1-7, rows 11-17. Door: col 8, rows 16-17."""
    add("DESK_FRONT", 1, 18)
    add("DESK_FRONT", 4, 18)
    add("PC_SIDE", 4, 12)
    add("DESK_SIDE", 4, 11)
    add("DESK_FRONT", 1, 13)
    add("CUSHIONED_CHAIR_SIDE", 3, 12, owner=seat("room_a_lead"))
    add("CUSHIONED_CHAIR_FRONT", 2, 15)
    add("CUSHIONED_CHAIR_FRONT", 3, 15)
    add("PC_FRONT_OFF", 2, 18)
    add("PC_FRONT_OFF", 5, 18)
    # Decor
    add("PLANT_2", 7, 13)
    add("CLOCK", 4, 17)
    add("HANGING_PLANT", 7, 17)
    add("HANGING_PLANT", 1, 17)
    add("DOUBLE_BOOKSHELF", 2, 17)
    add("DOUBLE_BOOKSHELF", 5, 17)
    add("CACTUS", 7, 18)

def decorate_left_b():
    """Interior: cols 1-7, rows 19-30. Door: col 8, rows 20-21."""
    add("PC_FRONT_OFF", 4, 26)
    add("WOODEN_CHAIR_BACK", 4, 27, owner=seat("room_b_seat_5"))
    add("WOODEN_CHAIR_BACK", 4, 20, owner=seat("room_b_seat_2"))
    add("PC_BACK", 4, 21)
    add("TABLE_FRONT", 3, 24)
    add("TABLE_FRONT", 3, 21)
    add("WOODEN_CHAIR_SIDE", 2, 22, owner=seat("room_b_seat_3"))
    add("WOODEN_CHAIR_SIDE", 2, 25, owner=seat("room_b_seat_4"))
    add("DESK_SIDE", 7, 26)
    add("PC_SIDE", 3, 25)
    add("PC_SIDE", 3, 22)
    add("WOODEN_CHAIR_BACK", 2, 19, owner=seat("room_b_seat_1"))
    add("WOODEN_CHAIR_BACK", 5, 19, owner=seat("room_b_seat_6"))
    add("PLANT", 7, 25)
    add("DESK_SIDE", 7, 22)
    add("WOODEN_CHAIR_SIDE", 6, 23)
    add("PC_SIDE", 7, 23)
    add("WOODEN_CHAIR_SIDE", 6, 27)
    add("PC_SIDE", 7, 27)
    add("COFFEE", 3, 26)
    add("COFFEE", 3, 23)
    add("CUSHIONED_BENCH", 6, 29)
    add("COFFEE", 3, 27)

def decorate_right_1():
    """Interior: cols 25-34, rows 7-13. Door: col 24, rows 12-13."""
    add("WOODEN_CHAIR_BACK", 27, 7, owner=seat("room_1_seat_1"))
    add("WOODEN_CHAIR_BACK", 32, 7, owner=seat("room_1_seat_2"))
    add("DESK_SIDE", 34, 8)
    add("PC_SIDE", 34, 9)
    add("WOODEN_CHAIR_SIDE", 33, 9, owner=seat("room_1_seat_3"))
    add("DESK_FRONT", 28, 11)
    add("DESK_FRONT", 31, 11)
    add("WOODEN_CHAIR_FRONT", 32, 10, owner=seat("room_1_seat_4"))
    add("WOODEN_CHAIR_FRONT", 29, 10)
    add("PC_BACK", 29, 11)
    add("PC_BACK", 32, 11)
    # Decor
    add("PLANT_2", 25, 9)
    add("PLANT_2", 34, 14)
    add("CLOCK", 27, 13)
    add("WHITEBOARD", 29, 13)
    add("HANGING_PLANT", 25, 13)
    add("HANGING_PLANT", 34, 13)
    add("DOUBLE_BOOKSHELF", 32, 13)
    add("CACTUS", 25, 14)
    add("COFFEE", 26, 7)
    add("COFFEE", 31, 7)
    add("COFFEE", 31, 12)
    add("COFFEE", 28, 12)

def decorate_right_2():
    """Interior: cols 25-34, rows 15-22. Door: col 24, rows 21-22."""
    add("WOODEN_CHAIR_BACK", 33, 19, owner=seat("room_2_seat_3"))
    add("PC_FRONT_OFF", 30, 18)
    add("TABLE_FRONT", 32, 16)
    add("TABLE_FRONT", 29, 16)
    add("WOODEN_CHAIR_FRONT", 30, 15, owner=seat("room_2_seat_1"))
    add("WOODEN_CHAIR_FRONT", 33, 15, owner=seat("room_2_seat_2"))
    add("WOODEN_CHAIR_SIDE", 28, 17)
    add("DESK_SIDE", 25, 16)
    add("PC_FRONT_OFF", 25, 17)
    add("PC_FRONT_OFF", 33, 18)
    add("PC_SIDE", 29, 17)
    add("PC_BACK", 30, 16)
    add("PC_BACK", 33, 16)
    add("WOODEN_CHAIR_BACK", 30, 19)
    # Decor
    add("PLANT_2", 34, 21)
    add("PLANT_2", 34, 23)
    add("PLANT_2", 25, 23)
    add("CLOCK", 27, 22)
    add("WHITEBOARD", 29, 22)
    add("HANGING_PLANT", 28, 22)
    add("HANGING_PLANT", 31, 22)
    add("DOUBLE_BOOKSHELF", 32, 22)
    add("COFFEE", 29, 18)
    add("COFFEE", 32, 17)
    add("COFFEE", 32, 18)
    add("CUSHIONED_BENCH", 26, 18)

def decorate_right_3():
    """Interior: cols 25-34, rows 24-30. Door: col 24, rows 25-26."""
    add("DESK_SIDE", 25, 27)
    add("PC_FRONT_OFF", 25, 28)
    add("TABLE_FRONT", 32, 25)
    add("TABLE_FRONT", 29, 25)
    add("PC_FRONT_OFF", 30, 27)
    add("PC_FRONT_OFF", 33, 27)
    add("PC_SIDE", 29, 26)
    add("WOODEN_CHAIR_SIDE", 28, 26, owner=seat("room_3_seat_3"))
    add("WOODEN_CHAIR_FRONT", 33, 24, owner=seat("room_3_seat_2"))
    add("WOODEN_CHAIR_FRONT", 30, 24, owner=seat("room_3_seat_1"))
    add("PC_BACK", 30, 25)
    add("PC_BACK", 33, 25)
    add("WOODEN_CHAIR_BACK", 30, 28, owner=seat("room_3_seat_4"))
    add("WOODEN_CHAIR_BACK", 33, 28)
    # Decor
    add("PLANT_2", 34, 29)
    add("CUSHIONED_BENCH", 26, 29)
    add("COFFEE", 29, 28)
    add("COFFEE", 32, 28)
    add("COFFEE", 32, 26)

def decorate_lounge():
    """Central lounge area."""
    add("LARGE_PLANT", 9, 11)
    add("LARGE_PLANT", 9, 27)
    add("LARGE_PLANT", 22, 27)
    add("LARGE_PLANT", 22, 7)
    add("CLOCK", 21, -1)
    add("WHITEBOARD", 8, -1)
    add("WHITEBOARD", 5, -1)
    add("DOUBLE_BOOKSHELF", 15, -1)
    add("DOUBLE_BOOKSHELF", 13, -1)
    add("LARGE_PAINTING", 2, -1)
    add("CLOCK", 7, -1)
    add("SOFA_FRONT", 18, 26)
    add("SOFA_FRONT", 15, 26)
    add("SOFA_FRONT", 12, 26)
    add("SOFA_SIDE", 11, 27)
    add("SOFA_SIDE", 11, 29)
    add("CUSHIONED_BENCH", 17, 26)

decorate_stoney()
decorate_kitchen()
decorate_left_a()
decorate_left_b()
decorate_right_1()
decorate_right_2()
decorate_right_3()
decorate_lounge()

layout = {
    "version": 1, "cols": cols, "rows": rows,
    "tiles": tiles, "furniture": furniture, "tileColors": tile_colors,
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
for out_path in [
    os.path.join(SCRIPT_DIR, "generated-layout.json"),
    os.path.join(os.path.expanduser("~"), ".pixel-agent", "layout.json"),
]:
    with open(out_path, "w") as f:
        json.dump(layout, f, indent=2)
