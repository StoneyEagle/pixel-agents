# Pixel Agents Asset Placement Rules

Every asset has specific placement rules based on its properties. Follow these to create natural-looking offices.

## Key Concepts

- **footprint** = how many tiles the item occupies (WxH where W=cols, H=rows)
- **backgroundTiles** = number of top rows that are "see-through" (the item renders behind characters in those rows). Items with backgroundTiles > 0 visually extend upward beyond their walkable area.
- **canPlaceOnWalls** = item renders ON a wall tile, not on floor
- **canPlaceOnSurfaces** = item can be placed ON TOP of a desk/table
- **Wall row** = the row that has wall tiles (type 0 or 1). Wall items go AT this row.
- **Door clearance** = never place furniture within 1 tile of a door opening

## Wall-Mounted Items (place ON wall rows)

These items have `canPlaceOnWalls: true`. Place them at the wall row coordinate.

### BOOKSHELF — 2x1
- Place: ON north wall (row = wall_row)
- Use: line them side by side for a library wall effect
- Spacing: can be adjacent (no gap needed)
- Best look: 2-4 bookshelves in a row along the back wall of a room

### DOUBLE_BOOKSHELF — 2x2
- Place: ON north wall (row = wall_row)
- Use: larger bookshelf, use for prominent walls
- Spacing: can be adjacent to BOOKSHELF
- Best look: alternate with regular BOOKSHELF for visual variety

### LARGE_PAINTING — 2x2
- Place: ON wall (row = wall_row)
- Use: decorative, 1 per wall section max
- Spacing: leave 1-2 tile gap from other wall items
- NEVER place in front of a doorway

### SMALL_PAINTING / SMALL_PAINTING_2 — 1x2
- Place: ON wall (row = wall_row)
- Use: fill gaps between larger wall items
- Spacing: works next to bookshelves or alone

### WHITEBOARD — 2x2
- Place: ON wall (row = wall_row)
- Use: 1 per team room, near desk area
- Best look: on a south or side wall so agents face it

### CLOCK — 1x2
- Place: ON wall (row = wall_row)
- Use: 1 per room max, usually near entrance or above desk
- Best look: corner position on the wall

### HANGING_PLANT — 1x2
- Place: ON wall (row = wall_row), also canPlaceOnSurfaces
- Use: between other wall items for greenery
- Best look: flanking a doorway or between bookshelves

## Desk Workstations (the main pattern)

A workstation = DESK + PC + CHAIR. Always place as a unit.

### DESK_FRONT — 3x2 (backgroundTiles: 1)
- Place: on floor, facing SOUTH (the "front" faces the viewer)
- The top row is background — visually the desk extends up
- **Standard workstation pattern:**
  ```
  Row N:   [DESK_FRONT at col, row]     ← desk (3 wide)
  Row N:   [PC_FRONT_OFF at col+1, row] ← PC on desk surface
  Row N+2: [WOODEN_CHAIR_FRONT at col+1, row+2] ← chair 2 rows below desk
  ```
- Spacing: leave 1 col gap between adjacent workstations
- Example: desk at (2,2), PC at (3,2), chair at (3,4)

### DESK_SIDE — 1x4 (backgroundTiles: 1)
- Place: against a side wall, facing east/west
- **Side workstation pattern:**
  ```
  [DESK_SIDE at col, row]           ← desk against wall (1 wide, 4 tall)
  [PC_FRONT_OFF at col, row+1]     ← PC on desk
  [WOODEN_CHAIR_SIDE at col+1, row+1] ← chair beside desk
  ```

### PC_FRONT_OFF — 1x2 (canPlaceOnSurfaces, backgroundTiles: 1)
- Place: ON a desk surface, 1 col right of desk's left edge
- NEVER place on floor — always on a desk
- The "off" variant is the default resting state

### WOODEN_CHAIR_FRONT — 1x2 (backgroundTiles: 1)
- Place: 2 rows BELOW the desk it belongs to
- Centered on the PC column of the desk
- This is where agents SIT — each chair = 1 seat

### WOODEN_CHAIR_BACK — 1x2
- Place: 1 row ABOVE the desk (behind it)
- Use: for the person SITTING at the desk (facing the door)
- CEO/boss desks use BACK chairs (power position — facing visitors)

### WOODEN_CHAIR_SIDE — 1x2
- Place: beside a DESK_SIDE
- Use: for side-desk workstations

## Tables (meeting/kitchen)

### SMALL_TABLE_FRONT — 2x2 (backgroundTiles: 1)
- Place: for meeting areas, kitchen counters
- Pair with CUSHIONED_CHAIR_FRONT 2 rows below
- Or use as a counter with COFFEE items on top

### COFFEE_TABLE — 2x2
- Place: in lounge areas, between sofas
- Pair with SOFA_FRONT above and CUSHIONED_CHAIR_FRONT below
- **Lounge cluster pattern:**
  ```
  [SOFA_FRONT at col, row]              ← sofa
  [COFFEE_TABLE at col, row+2]          ← table in front of sofa
  [CUSHIONED_CHAIR_FRONT at col-1, row+3] ← chair facing sofa
  ```

### TABLE_FRONT — 3x4 (backgroundTiles: 1)
- Place: conference/meeting rooms only — it's BIG
- Surround with WOODEN_CHAIR_FRONT on sides
- 1 per room max

## Seating

### CUSHIONED_CHAIR_FRONT — 1x1
- Place: facing tables, in meeting areas, as guest chairs
- Pair with COFFEE_TABLE or SMALL_TABLE_FRONT
- NOT for workstations (use WOODEN_CHAIR for desks)

### CUSHIONED_BENCH — 1x1
- Place: kitchen bar stools, casual seating
- Line up in a row along a counter

### SOFA_FRONT — 2x1
- Place: against walls in lounge/break areas
- Pair with COFFEE_TABLE in front
- 1-2 per lounge area

### SOFA_BACK — 2x1
- Place: facing away (for conversation pits — sofa facing sofa)
- Put COFFEE_TABLE between SOFA_FRONT and SOFA_BACK

### SOFA_SIDE — 1x2
- Place: against side walls
- Good for corners

### WOODEN_BENCH — 1x1
- Place: bar stools, casual seating along counters
- Line up 2-3 in a row

## Plants & Decor

### LARGE_PLANT — 2x3
- Place: room corners, beside doorways (but NOT blocking them)
- 1-2 per room max — they're big
- Leave 1 tile clearance from doors

### PLANT / PLANT_2 — 1x2 (backgroundTiles: 1)
- Place: room corners, end of desk rows, beside doors
- Alternate PLANT and PLANT_2 for variety
- 2-4 per room

### CACTUS — 1x2 (backgroundTiles: 1)
- Place: on desks or in corners
- Use sparingly — 1-2 per room for variety

### POT — 1x1
- Place: anywhere — on floors, beside furniture
- Use to fill small gaps
- Good next to sofas, on counters

### COFFEE — 1x1 (canPlaceOnSurfaces)
- Place: ON tables and desk surfaces
- Use in kitchen (on counters) and on meeting tables
- 1-2 per table

### BIN — 1x1
- Place: corner of kitchen or near desk area
- 1 per room max

## Room Composition Patterns

### Workstation Room (team room)
```
North wall: DOUBLE_BOOKSHELF + BOOKSHELF + SMALL_PAINTING
Row 2:      DESK_FRONT(col 2) + PC(col 3) | DESK_FRONT(col 6) + PC(col 7)
Row 4:      CHAIR(col 3)                  | CHAIR(col 7)
Row 6:      DESK_FRONT(col 2) + PC(col 3) | DESK_FRONT(col 6) + PC(col 7)
Row 8:      CHAIR(col 3)                  | CHAIR(col 7)
Corners:    PLANT bottom-left, PLANT_2 bottom-right
South wall: WHITEBOARD
```

### CEO Office
```
North wall: DOUBLE_BOOKSHELF x2 + LARGE_PAINTING + CLOCK
Center:     DESK_FRONT (row 3-4) with PC, WOODEN_CHAIR_BACK behind desk
Row 6-7:    CUSHIONED_CHAIR_FRONT x2 (guest chairs facing desk)
Left side:  SOFA_FRONT + COFFEE_TABLE + COFFEE
Corners:    LARGE_PLANT x2, PLANT x2
```

### Kitchen / Break Room
```
North wall: SMALL_TABLE_FRONT x2-3 (counter) + COFFEE x3
Row 3:      WOODEN_BENCH x3 (bar stools along counter)
East side:  SMALL_TABLE_FRONT (eating nook) + CUSHIONED_CHAIR x2
Corner:     BIN, CACTUS
```

### Lounge
```
North wall: DOUBLE_BOOKSHELF + LARGE_PAINTING + BOOKSHELF
Center:     SOFA_FRONT + COFFEE_TABLE + CUSHIONED_CHAIR (cluster)
Or:         SOFA_FRONT facing SOFA_BACK with COFFEE_TABLE between
Corners:    PLANT, PLANT_2, LARGE_PLANT
South wall: HANGING_PLANT, SMALL_PAINTING
```

## Door Rules
- Doors are 2 tiles wide (2 columns cleared of wall)
- NEVER place furniture at door coordinates or 1 tile adjacent
- Check all door positions BEFORE placing furniture near walls
- Paintings/bookshelves on the same wall as a door must be 2+ tiles away
