"""The single level, its five clues and the exhaustive solution check."""

from collections.abc import Callable
from dataclasses import dataclass
from itertools import permutations
from operator import lt

Order = tuple[str, ...]
START: Order = ("Kite", "Leaf", "Sun", "Bell", "Moon", "Star")


@dataclass(frozen=True)
class Clue:
    text: str
    tiles: tuple[str, str]
    matches: Callable[[int, int], bool]


CLUES = (
    Clue("Sun and Moon occupy the two ends.", ("Sun", "Moon"),
         lambda a, b: {a, b} == {0, len(START) - 1}),
    Clue("Kite is immediately to the left of Bell.", ("Kite", "Bell"),
         lambda a, b: a + 1 == b),
    Clue("Exactly one tile separates Sun and Bell.", ("Sun", "Bell"),
         lambda a, b: abs(a - b) == 2),
    Clue("Leaf is next to Moon.", ("Leaf", "Moon"),
         lambda a, b: abs(a - b) == 1),
    Clue("Star is somewhere to the left of Leaf.", ("Star", "Leaf"), lt),
)


def evaluate(order: Order) -> tuple[bool, ...]:
    """Return one result per clue in display order."""
    positions = {name: i for i, name in enumerate(order)}
    return tuple(
        clue.matches(positions[clue.tiles[0]], positions[clue.tiles[1]])
        for clue in CLUES
    )


def analyze() -> tuple[tuple[int, ...], list[Order]]:
    """Count the orders satisfying the first 0, 1, ... clues and keep winners."""
    counts = [0] * (len(CLUES) + 1)
    solutions = []
    for order in permutations(START):
        counts[0] += 1
        for i, passed in enumerate(evaluate(order), start=1):
            if not passed:
                break
            counts[i] += 1
        else:
            solutions.append(order)
    return tuple(counts), solutions


if __name__ == "__main__":
    counts, solutions = analyze()
    print("Remaining orders:", " -> ".join(map(str, counts)))
    if len(solutions) != 1:
        raise SystemExit(f"Expected one solution, found {len(solutions)}")
    print("Unique solution:", " | ".join(solutions[0]))
