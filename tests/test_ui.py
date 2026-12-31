"""Exercise a real Tk canvas without showing the game window."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from puzzle import START

try:
    import tkinter as tk
except ImportError:
    tk = None


@unittest.skipIf(tk is None, "Tkinter unavailable")
class BoardTests(unittest.TestCase):
    def setUp(self):
        from ui import Board

        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Cannot open a Tk display: {exc}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.board = Board(self.root)
        self.board._resize(SimpleNamespace(width=1000, height=742))

    def click(self, x, y):
        self.board._click(SimpleNamespace(x=x, y=y))

    def key(self, symbol, code=0, state=0):
        self.board._key(SimpleNamespace(keysym=symbol, char=symbol, keycode=code, state=state))

    def test_clicks_and_restart_during_animation(self):
        self.click(115, 215)
        self.assertEqual(self.board.game.selected, 0)
        self.click(577, 215)
        self.assertEqual(self.board.game.moves, 1)
        self.assertIn("1 of 5 met", self.text())
        self.click(115, 215)  # The cards haven't reached their new slots yet.
        self.assertIsNone(self.board.game.selected)
        self.click(885, 65)
        self.assertEqual(self.board.game.order, START)
        self.assertIsNone(self.board._animation)
        self.assertNotIn("Undo", self.board.targets)

    def test_letterboxed_board_and_clue_hover(self):
        self.board._resize(SimpleNamespace(width=900, height=520))
        sun = self.board.bbox("Sun")
        self.board._motion(SimpleNamespace(x=400, y=320))
        self.assertLess(self.board.bbox("Sun")[1], sun[1])
        self.assertEqual(self.board.bbox("Moon")[1], self.board.bbox("Sun")[1])
        self.assertGreater(self.board.bbox("Kite")[1], self.board.bbox("Sun")[1])
        self.click(613, 150)
        self.assertEqual(self.board.game.order[self.board.game.selected], "Moon")
        self.key("Escape")
        self.assertIsNone(self.board.game.selected)

    def text(self):
        return [self.board.itemcget(item, "text") for item in self.board.find_all()
                if self.board.type(item) == "text"]

    def test_win_explanation_and_keyboard_undo(self):
        # Run the actual scheduled Tk callbacks, advancing game time only.
        with patch("ui.monotonic", return_value=0) as clock:
            for digit in "1424134656":
                self.key(digit)
            self.assertTrue(self.board.game.won)
            clock.return_value = 1
            self.root.after(100, self.root.quit)
            self.root.mainloop()
            self.assertTrue(self.board.find_withtag("confetti"))
            clock.return_value = 3
            self.root.after(100, self.root.quit)
            self.root.mainloop()
            self.assertIsNone(self.board._animation)
            self.assertFalse(self.board.find_withtag("confetti"))
        self.click(810, 392)
        self.assertIn("Back to clues", self.text())
        self.assertEqual(self.board.counts, (720, 48, 12, 4, 2, 1))
        self.key("z", 90, state=4)
        self.assertFalse(self.board.game.won)
        self.assertEqual(self.board.game.moves, 4)
        self.assertIn("4 of 5 met", self.text())
        self.key("r", 82)
        self.assertEqual(self.board.game.order, START)

    def test_windows_virtual_keys_with_a_non_latin_layout(self):
        if self.root.tk.call("tk", "windowingsystem") != "win32":
            self.skipTest("Windows virtual keys only")
        self.key("1")
        self.key("3")
        self.key("Cyrillic_ya", 90, state=4)
        self.assertEqual(self.board.game.moves, 0)
        self.key("5")
        self.key("Cyrillic_ka", 82)
        self.assertIsNone(self.board.game.selected)
