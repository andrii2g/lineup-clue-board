"""State transitions for the board, independent of the display."""

from puzzle import START, evaluate

Swap = tuple[int, int]


class Game:
    def __init__(self):
        self.order = START
        self.selected: int | None = None
        self._history: list[Swap] = []

    @property
    def moves(self) -> int:
        return len(self._history)

    @property
    def results(self) -> tuple[bool, ...]:
        return evaluate(self.order)

    @property
    def won(self) -> bool:
        return all(self.results)

    def choose(self, index: int) -> Swap | None:
        """Select a slot, deselect it or finish a swap. Slots are zero-based."""
        if self.won or not 0 <= index < len(self.order):
            return None
        first = self.selected
        if first is None:
            self.selected = index
            return None
        self.selected = None
        if first == index:
            return None
        pair = (first, index)
        self._swap(*pair)
        self._history.append(pair)
        return pair

    def _swap(self, first: int, second: int) -> None:
        tiles = list(self.order)
        tiles[first], tiles[second] = tiles[second], tiles[first]
        self.order = tuple(tiles)

    def undo(self) -> Swap | None:
        self.selected = None
        if not self._history:
            return None
        pair = self._history.pop()
        self._swap(*pair)
        return pair

    def restart(self) -> None:
        self.order = START
        self.selected = None
        self._history.clear()
