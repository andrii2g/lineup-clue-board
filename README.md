# Lineup Clue Board

Six illustrated tiles, five clues, one possible lineup. Swap any two tiles and watch
the clues change. A move that puts the Sun in the right place might separate the
Leaf from the Moon.

![Two clues are met. Hovering over the Kite and Bell clue highlights the pair in the wrong order.](docs/board.jpg)

## Play

Use Python 3.10 or newer with Tkinter on a desktop. The game uses only the
standard library. From the repository root, run

```sh
python main.py
```

If your system calls Python 3 `python3`, use that command instead. You can check
Tkinter with `python -m tkinter`. It should open a small demonstration window.

Click a tile to select it, then another to swap their places. Hover over a clue
to highlight its two tiles. A green check means the current order satisfies
that clue. Get all five checks at once to win. There is no timer or move limit.

| Action | Mouse | Keyboard |
| --- | --- | --- |
| Select a tile or complete a swap | Click a tile | `1`–`6` by position |
| Cancel a selection | Click the same tile again | `Esc` |
| Take back a move | Undo | `Ctrl+Z` or `Backspace` |
| Restore the starting row | Restart | `R` or `F2` |
| Toggle the explanation after winning | How the clues work / Back to clues | `H` |

**Try one move.** From the starting row, click Kite and then Bell. Sun is now
third and Bell is first, so exactly one tile separates them. The third clue
turns green, the counter reads **1 of 5 met**, and Undo restores the opening row.

## Why there is only one solution

There are 6 choices for the first tile, 5 for the next, and so on.
That gives 6 × 5 × 4 × 3 × 2 × 1 = **720** distinct orders.
The first clue leaves just two ways to choose the ends and 24 ways to fill
the middle, for 48 orders in total.

The game and the exhaustive check both use the five predicates in
[`puzzle.py`](puzzle.py). Applying them in display order leaves
**720 → 48 → 12 → 4 → 2 → 1** arrangements. The tests also remove each clue
in turn and check that multiple solutions return.

<details>
<summary>Reveal the deduction and the solved board</summary>

Moon cannot be first. Leaf would have to be second, leaving only the occupied
first slot for Star to its left. So Moon is last, Sun is first, and Leaf is
fifth. Bell must be third with exactly one tile between it and Sun. Kite goes
immediately before Bell, leaving the fourth slot for Star.

![Solved board with the number of possible orders before and after every clue](docs/solution.jpg)

</details>

## Run the checks

```sh
python -m unittest -v
```

The puzzle and game tests run without a display. The UI tests use a hidden
Tk window and skip if Tk or a display is unavailable. One shortcut test is
specific to Windows.

To print the counts and the winning order directly, run `python puzzle.py`.
