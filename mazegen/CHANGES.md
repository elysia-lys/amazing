# mazegen: old logic vs new logic

`mazegen_old/` contains the generator logic exactly as the original
`generate_maze.py` had it, written in the new file layout. `mazegen/` (this
folder) is the fixed version. The two folders differ **only** by the 4 logic
fixes below and by the docstrings that describe them. To see the raw diff
yourself:

```bash
diff -ru mazegen_old mazegen
```

| #   | What changed                                                                                    | File           | Subject rule it fixes                                                                               |
| --- | ----------------------------------------------------------------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------- |
| 1   | The outer border stays closed at the entry and exit                                             | `generator.py` | *"there must be walls at the external borders"*                                                     |
| 2   | The "42" is centred on the centre cell, with a free ring around it (minimum 9x7 instead of 7x5) | `pattern.py`, `generator.py` | *"the four corners and the centre are open corridors"*, *"full connectivity and no isolated cells"* |
| 3   | `seed=None` picks a seed **and stores it**                                                      | `generator.py` | *"reproducibility via a seed is required"*                                                          |
| 4   | Entry or exit on a "42" cell raises `ValueError`                                                | `generator.py` | *"Entry and exit exist … inside the maze bounds"*, *"must always provide a clear error message"*    |

`grid.py` and `solver.py` are **identical** in both folders.

---

## 1. The outer border stays closed

### The diff

`generator.py`: the method that opened the border is gone…

```diff
-    def open_entrance_exit(self) -> None:
-        """OLD LOGIC: open the border wall next to the entry and the exit.
-
-        The side opened is the first that matches: W if x == 0, else E
-        if x is the last column, else N if y == 0, else S if y is the
-        last row.
-        """
-        for x, y in (self.entry, self.exit):
-            if x == 0:
-                self.maze[y][x]["W"] = 0
-            elif x == self.width - 1:
-                self.maze[y][x]["E"] = 0
-            elif y == 0:
-                self.maze[y][x]["N"] = 0
-            elif y == self.height - 1:
-                self.maze[y][x]["S"] = 0
```

…and so is its call at the end of `generate_perfect_maze()`:

```diff
             visited[y][x] = True

-        self.open_entrance_exit()
         return self.maze
```

Class docstring:

```diff
-    cell. OLD LOGIC: the border wall next to the entry and next to the
-    exit is opened.
+    cell. The outer border is always closed.
```

### Why

The old code made a "door" in the outer wall, like a paper maze where you walk
in from outside. The subject says the opposite: *"As entry and exit are
specific cells, there must be walls at the external borders."* The entry and
exit are just cells inside the maze, marked by their coordinates. They don't
need a gap in the wall.

You can see it in the output file. With entry `(0, 0)`, the old top-left
cell had its West wall open, so its hex digit lost the `8` (West) bit.

```
old: maze[0][0]["W"] == 0      new: maze[0][0]["W"] == 1
```

### Side effect: imperfect mazes come out different

The imperfect generator counts how many walls of a cell are open, using
`count_open_walls()`. It does this in two places:

- `connect_key_cells()` makes sure the 4 corners and the centre each have
  at least 2 openings;
- `find_dead_ends()` finds cells with exactly 1 opening.

In the old code the border gap counted as an opening. So an entry corner
with one real corridor plus the gap looked like it already had 2 openings
and was left alone, even though a player could only leave it one way.
Example, 21x15, seed 3, right after the perfect-maze step:

```
open walls of corner (0, 0):   old = 2 (1 corridor + border gap)   new = 1
```

Now that corner gets a real second opening. From that point the random
choices happen in a different order, so the rest of the imperfect maze is
also different. **This is the only reason** old and new imperfect mazes differ.
To check that, I put the two border gaps back into the new code, and it then
gave the same result as the old code on 120 out of 120 mazes.

---

## 2. Where the "42" goes (`pattern.py`, `generator.py`)

### The diff

```diff
-    if width < 7 or height < 5:
+    left = (width - 1) // 2 - 3
+    top = height // 2 - 2
+    right = left + len(PATTERN[0])
+    bottom = top + len(PATTERN)
+    if left < 1 or top < 1 or right > width - 1 or bottom > height - 1:
         return []
-    left = (width - 7) // 2
-    top = (height - 5) // 2
```

`generator.py`, the centre in `connect_key_cells()`:

```diff
-            (self.width // 2, self.height // 2),
+            ((self.width - 1) // 2, self.height // 2),
```

The docstring of `get_logo_cells()` and the 7x5 → 9x7 line in
`__init__.py` change to match (see section 5).

### How the new formula works

The pattern is 7 wide and 5 tall:

```
col: 0123456
     #...###   row 0
     #.....#   row 1
     ###.###   row 2    ← (col 3, row 2) is the middle, and col 3 is always '.'
     ..#.#..   row 3
     ..#.###   row 4
```

- **Old:** the pattern's *top-left corner* is placed so that the pattern is
  roughly centred: `left = (width - 7) // 2`.
- **New:** the pattern's *middle cell* `(3, 2)` is placed exactly on the
  maze centre `((width - 1) // 2, height // 2)`. So
  `left = (width - 1) // 2 - 3` and `top = height // 2 - 2`.

An even width has two middle columns. The old centre `width // 2` (in
`connect_key_cells()`) is the right one, but the old pattern lands one
column further left, so the centre falls on a `#` cell (column 4 of the
pattern). The new code uses the left one, `(width - 1) // 2`, in both
places, so the centre is always column 3. For odd widths
`(width - 1) // 2 == width // 2`, so nothing changes there. With an even
height, the old formula also puts the pattern one row higher.

The size check also changed. The old code only checked that 7x5 fits. The
new one demands **at least one free cell on every side** of the pattern
(`left >= 1`, `right <= width - 1`, …), which means a maze of at least
(7 + 2) x (5 + 2) = **9x7**.

### Why: what went wrong with the old placement (seed 1, entry (0,0))

| Maze | Old top-left of the 42 | New | What was wrong with the old one |
|---|---|---|---|
| 7x5 | (0, 0) | no 42 (too small) | Generation starts at (0, 0), which was a 42 cell, so 2 cells of the pattern got opened. Only 11 of the 17 normal cells could be reached. The cells at the bottom-left of the "4" were boxed in by the pattern and the border |
| 8x6 | (0, 0) | no 42 (too small) | (0, 0) was a 42 cell again, and 1 pattern cell got opened. The centre (4, 3) was a 42 cell |
| 20x15 | (6, 5) | (6, 5), centre now (9, 7) | The centre (10, 7) was a closed 42 cell |
| 21x15 | (7, 5) | (7, 5) | nothing: odd width, same position |

The subject rules that were broken:

- *"The structure ensures full connectivity and no isolated cells (except
  the '42' pattern)"*: broken at 7x5.
- *"the four corners and the centre are open corridors … the player starts
  in the centre"* (imperfect mode): broken at every even width.
- The 42 must be drawn by *"fully closed cells"*: broken at 7x5 and 8x6.

When the maze is too small, `get_logo_cells()` returns `[]` and
`a_maze_ing.py` prints the error message, as the subject asks.

---

## 3. A seed is always stored (`generator.py`)

### The diff

```diff
-        self.seed = seed
+        self.seed: int = (
+            seed if seed is not None else random.randrange(1_000_000_000)
+        )
         self.rng = random.Random(self.seed)
```

```diff
-        seed: Seed of the random generator. OLD LOGIC: None gives a
-            different maze at each generation, and `self.seed` stays
-            None, so that maze cannot be generated again.
+        seed: Seed of the random generator. None picks a random seed,
+            which is then stored in `self.seed` so the maze can be
+            generated again.
```

### Why

`random.Random(None)` seeds itself from the operating system, so you get a
different maze each time, and nobody knows which seed made it. If you liked
a maze, or found a bug in one, you had no way to get it back.

Now, when no seed is given, the generator picks a number itself and keeps
it in `self.seed`. `a_maze_ing.py` prints it (`Maze written to maze.txt
(seed 794319434)`). Put that number in `config.txt` and you get the same
maze again.

```
old: seed=None → generator.seed is None, two generate() calls give 2 different mazes
new: seed=None → generator.seed == 794319434, and seed=794319434 rebuilds the same maze
```

The subject: *"The maze must be randomly generated, but reproducibility via
a seed is required."* `self.seed` is now always an `int`, which also
simplifies the type hints.

---

## 4. Entry or exit on the 42 is refused (`generator.py`)

### The diff

```diff
         self.logo_cells: list[Cell] = get_logo_cells(width, height)
+        if entry in self.logo_cells or exit in self.logo_cells:
+            raise ValueError("Entry and exit cannot be inside the 42 pattern")
```

```diff
+    Raises:
+        ValueError: If the entry or the exit is a cell of the "42"
+            pattern (those cells are always closed).
```

### Why

The 42 cells have all 4 walls closed, so an entry or exit on one of them can
never be reached. The old code accepted it silently and produced a maze with
no solution:

```
old: MazeGenerator(20, 15, entry=(6, 5), ...) → solve() == []   (no path, no error)
new: MazeGenerator(20, 15, entry=(6, 5), ...) → ValueError: Entry and exit cannot be inside the 42 pattern
```

The old program never hit this case, because `config.py` only accepted
entry/exit cells **on the border**, and the 42 is never on the border. That
border-only rule existed because of the door of change 1. Once the doors
were removed, the rule was dropped (the subject only asks for
*"inside the maze bounds"*), so this check became necessary.
`a_maze_ing.py` prints it as `Generation error: ...`.

---

## 5. Documentation only (`__init__.py`)

No code change. The package docstring describes the new behaviour:

```diff
-"""mazegen_old - the ORIGINAL generator logic, before the subject fixes.
-
-Same files and same API as `mazegen`, but the logic of the old
-generate_maze.py: ...
-
-Original documentation of the package:
+"""mazegen - a reusable maze generator (package of the A-Maze-ing project).
```

```diff
-    from mazegen_old import MazeGenerator, path_to_letters
+    from mazegen import MazeGenerator, path_to_letters
```

```diff
-maze; None = a different random maze at each generate()).
+maze; None = random seed, stored afterwards in gen.seed).
```

```diff
-maze is smaller than 7x5).
+maze is smaller than 9x7).
```

---

## 6. What is the same in both

These are identical in `mazegen_old` and `mazegen`:

- `grid.py` (`DIRECTIONS`, `OPPOSITE`, `step()`) and `solver.py` (BFS,
  `path_to_letters()`);
- the perfect maze: DFS with a stack, starting at (0, 0), 42 cells marked as
  visited;
- the imperfect maze: `connect_key_cells()` (apart from the centre of
  change 2), `open_random_walls()`, `remove_dead_ends()`, `has_open_3x3()`;
- the random generator (`random.Random`), and the order of every random
  call;
- the API: `generate()`, `solve()`, `maze`, `logo_cells`, `seed`.

So for perfect mazes with a given seed and a 42 in the same place (odd
sizes), old and new give **the same maze**, apart from the 2 border walls
of change 1.

## 7. How this was checked

- `mazegen_old` gives exactly the same results as the original
  `generate_maze.py` + `maze_solver.py`: the same maze, the same 42 cells
  and the same solution in 480 out of 480 cases. Those cases cover perfect
  and imperfect mode, 10 sizes from 2x2 to 40x30 including 7x5 and 8x6,
  3 entry/exit pairs and 8 seeds.
- Old vs new perfect mazes (120 cases, odd sizes): the only differences are
  the 2 border walls.
- Old vs new imperfect mazes (120 cases): all different. With the 2 border
  gaps put back into the new code, all 120 are identical. So change 1 is
  the only cause.
- New mazes (240 cases): every subject rule holds.
  - Walls agree on both sides, the border is closed, and the 42 cells are
    closed.
  - Every other cell can be reached, and there is no open 3x3 area.
  - Perfect mazes have no loop; imperfect ones have at least 2.
  - The same seed gives the same maze.
- After the centre moved to `(width - 1) // 2` (720 cases: 15 sizes from
  9x7 to 41x31, 3 entry/exit pairs, both modes, 8 seeds): all the rules
  above still hold, and in imperfect mode the 4 corners and the centre
  have at least 2 openings. Odd widths give exactly the same mazes as
  before.
