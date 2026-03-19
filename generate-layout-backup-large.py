import json
import os

cols = 52
rows = 46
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
# LOCKED ROOMS — DO NOT TOUCH
# ============================================

def build_stoney_office():
    """Stoney's CEO office. Finalized — do not modify."""
    walls(0, 0, 13, 25)
    fill(1, 1, 12, 24, F)
    s(13, 22, F2); s(13, 23, F2)

def build_kitchen():
    """Kitchen / break room. Finalized — do not modify."""
    walls(0, 26, 8, 51)
    fill(1, 27, 7, 50, F2)
    s(8, 28, F2); s(8, 29, F2)
    s(8, 32, W); s(8, 33, W)

def build_left_room_a():
    """Left room A. Finalized — do not modify."""
    walls(13, 0, 25, 10)
    fill(14, 1, 24, 9, F)
    s(22, 10, F2); s(23, 10, F2)

def build_left_room_b():
    """Left room B. Finalized — do not modify."""
    walls(25, 0, 45, 10)
    fill(26, 1, 44, 9, F)
    s(27, 10, F2); s(28, 10, F2)

def build_right_room_1():
    """Right room 1. Finalized — do not modify."""
    walls(8, 34, 19, 51)
    fill(9, 35, 18, 50, F)
    s(16, 34, F2); s(17, 34, F2)

def build_right_room_2():
    """Right room 2. Finalized — do not modify."""
    walls(19, 34, 32, 51)
    fill(20, 35, 31, 50, F)
    s(29, 34, F2); s(30, 34, F2)

def build_right_room_3():
    """Right room 3. Finalized — do not modify."""
    walls(32, 34, 45, 51)
    fill(33, 35, 44, 50, F)
    s(34, 34, F2); s(35, 34, F2)

# ============================================
# BUILD
# ============================================

# Outer shell + carpet base
walls(0, 0, 45, 51)
fill(1, 1, 44, 50, F2)

# Locked rooms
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
        if r <= 8 and c >= 26:
            tile_colors.append(KITCHEN_CLR)
        else:
            tile_colors.append(CARPET_CLR)
    else:
        tile_colors.append(WOOD_CLR)

furniture = []
def add(t, c, r):
    furniture.append({"type": t, "col": c, "row": r})

def workstation(col, row):
    """South-facing workstation: desk + PC + chair."""
    add("DESK_FRONT", col, row)
    add("PC_FRONT_OFF", col+1, row)
    add("WOODEN_CHAIR_FRONT", col+1, row+2)

# ============================================
# DECORATE — furniture per room
# ============================================

def decorate_stoney():
    """Stoney's CEO office. Interior: cols 1-24, rows 1-12. Door: row 13, cols 22-23."""
    # Desk centered, facing south — power position
    add("DESK_FRONT", 10, 4)
    add("PC_FRONT_OFF", 11, 4)
    add("PC_FRONT_OFF", 13, 4)
    add("WOODEN_CHAIR_BACK", 12, 3)
    # Guest chairs facing desk
    add("CUSHIONED_CHAIR_FRONT", 10, 7)
    add("CUSHIONED_CHAIR_FRONT", 13, 7)
    # Sofa area — left side
    add("SOFA_FRONT", 2, 9)
    add("COFFEE_TABLE", 2, 7)

def decorate_kitchen():
    """Kitchen. Interior: cols 27-50, rows 1-7. Door: row 8, cols 28-29."""
    # Counter along north wall
    add("SMALL_TABLE_FRONT", 31, 1)
    add("SMALL_TABLE_FRONT", 34, 1)
    add("SMALL_TABLE_FRONT", 37, 1)
    add("COFFEE", 33, 1)
    add("COFFEE", 36, 1)
    # Bar stools
    add("WOODEN_BENCH", 32, 3)
    add("WOODEN_BENCH", 35, 3)
    add("WOODEN_BENCH", 38, 3)
    # Eating area — right side
    add("SMALL_TABLE_FRONT", 44, 3)
    add("CUSHIONED_CHAIR_FRONT", 43, 5)
    add("CUSHIONED_CHAIR_FRONT", 46, 5)

def decorate_left_a():
    """Left room A. Interior: cols 1-9, rows 14-24. Door: col 10, rows 22-23."""
    # 2 workstations stacked
    workstation(2, 15)
    workstation(2, 19)

def decorate_left_b():
    """Left room B. Interior: cols 1-9, rows 26-44. Door: col 10, rows 27-28."""
    # 3 workstations stacked — big room
    workstation(2, 27)
    workstation(2, 31)
    workstation(2, 35)

def decorate_right_1():
    """Right room 1. Interior: cols 35-50, rows 9-18. Door: col 34, rows 16-17."""
    # 2 workstations side by side
    workstation(38, 10)
    workstation(44, 10)
    # Second row
    workstation(38, 14)

def decorate_right_2():
    """Right room 2. Interior: cols 35-50, rows 20-31. Door: col 34, rows 29-30."""
    # 2x2 workstations
    workstation(38, 21)
    workstation(44, 21)
    workstation(38, 25)
    workstation(44, 25)

def decorate_right_3():
    """Right room 3. Interior: cols 35-50, rows 33-44. Door: col 34, rows 34-35."""
    # Arc's office — desk + review table
    workstation(40, 34)
    # Review area
    add("SMALL_TABLE_FRONT", 44, 38)
    add("CUSHIONED_CHAIR_FRONT", 43, 40)
    add("CUSHIONED_CHAIR_FRONT", 46, 40)
    # Sofa
    add("SOFA_FRONT", 38, 42)
    add("COFFEE_TABLE", 38, 40)

def decorate_lounge():
    """Central lounge area."""
    # Sofa cluster — left side
    add("SOFA_FRONT", 15, 20)
    add("COFFEE_TABLE", 15, 22)
    add("CUSHIONED_CHAIR_FRONT", 14, 24)
    add("CUSHIONED_CHAIR_FRONT", 17, 24)
    # Sofa cluster — right side
    add("SOFA_FRONT", 24, 30)
    add("COFFEE_TABLE", 24, 32)
    add("CUSHIONED_CHAIR_FRONT", 23, 34)
    add("CUSHIONED_CHAIR_FRONT", 26, 34)
    # Standing area
    add("SMALL_TABLE_FRONT", 19, 38)
    add("CUSHIONED_CHAIR_FRONT", 18, 40)
    add("CUSHIONED_CHAIR_FRONT", 21, 40)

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

for out_path in [
    "C:/Projects/pixel-agents/nomercy-office.json",
    os.path.join(os.path.expanduser("~"), ".pixel-agent", "layout.json"),
]:
    with open(out_path, "w") as f:
        json.dump(layout, f, indent=2)
