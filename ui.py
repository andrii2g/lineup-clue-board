"""Scalable Tkinter board. Positions are in a 1000 × 742 design space."""

import tkinter as tk
from math import cos, sin
from time import monotonic
from tkinter import font

from game import Game
from puzzle import CLUES, START, Clue, analyze
from tiles import INK, draw_tile

WIDTH, HEIGHT = 1000, 742
PAPER = "#faf7ee"
WHITE = "#fffefa"
MUTED = "#556278"
GREEN = "#157557"
YELLOW = "#ffcf57"
TINTS = {
    "Kite": "#ffdfd3", "Leaf": "#d7f2d8", "Sun": "#fff1b6",
    "Bell": "#ffe5bf", "Moon": "#dbe6ff", "Star": "#ebe0ff",
}
LEFT, STRIDE, CARD_W = 44, 154, 142
TOP, CARD_H = 132, 186
ROWS_Y, ROW_H = 430, 54


class Board(tk.Canvas):
    def __init__(self, parent: tk.Tk):
        super().__init__(parent, bg=PAPER, highlightthickness=0, takefocus=True)
        self.game = Game()
        self.targets = {}
        self.hover = None
        self._animation = None
        self.counts = ()
        families = set(font.families(parent))
        default = font.nametofont("TkDefaultFont").actual("family")
        self.body = "Segoe UI" if "Segoe UI" in families else default
        self.display = next((f for f in ("Arial Rounded MT Bold", "Trebuchet MS")
                             if f in families), self.body)
        self.bind("<Configure>", self._resize)
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda event: self._set_hover(None))
        self.bind("<Button-1>", self._click)
        parent.bind("<Key>", self._key)

    def _resize(self, event):
        self.s = min(event.width / WIDTH, event.height / HEIGHT)
        self.dx = (event.width - WIDTH * self.s) / 2
        self.dy = (event.height - HEIGHT * self.s) / 2
        self.redraw()

    def _at(self, *coords):
        return [v * self.s + (self.dy if i % 2 else self.dx)
                for i, v in enumerate(coords)]

    def _text(self, x, y, text, size, *, color=INK, bold=False, center=False, tags=()):
        face = self.display if bold else self.body
        weight = "bold" if bold else "normal"
        self.create_text(*self._at(x, y), text=text, fill=color,
                         anchor="center" if center else "w", tags=tags,
                         font=(face, -round(size * self.s), weight))

    def _box(self, x, y, w, h, r, fill, edge="", width=2, tags=()):
        right, bottom = x + w, y + h
        points = self._at(
            x+r, y, right-r, y, right, y, right, y+r,
            right, bottom-r, right, bottom, right-r, bottom,
            x+r, bottom, x, bottom, x, bottom-r, x, y+r, x, y,
        )
        self.create_polygon(points, smooth=True, fill=fill, outline=edge,
                            width=width * self.s, tags=tags)

    def _circle(self, x, y, r, fill, edge="", width=2, tags=()):
        self.create_oval(*self._at(x-r, y-r, x+r, y+r), fill=fill, outline=edge,
                         width=width * self.s, tags=tags)

    def _line(self, *points, color=INK, width=2, smooth=False):
        self.create_line(*self._at(*points), fill=color, width=width * self.s,
                         capstyle="round", joinstyle="round", smooth=smooth)

    def _art(self, name, x, y, size, tags=()):
        draw_tile(self, name, *self._at(x, y), size * self.s, tags=tags)

    def redraw(self):
        # Resizing or taking another action ends a tween at its final order.
        if self._animation is not None:
            self.after_cancel(self._animation)
            self._animation = None
        self.delete("all")
        self.targets.clear()
        self._header()
        for i, name in enumerate(self.game.order):
            self._card(i, name)
        self._clues()

    def _header(self):
        # A little fan of cards as the game's mark.
        for coords, fill in [
            ((43, 51, 77, 40, 91, 82, 57, 93), "#ff927f"),
            ((64, 39, 99, 45, 91, 89, 56, 83), "#9edfb7"),
        ]:
            self.create_polygon(self._at(*coords), fill=fill, outline=INK,
                                width=self.s*2, joinstyle="round")
        self._box(58, 50, 40, 49, 7, YELLOW, INK)
        self._art("Star", 78, 74, 30)
        self._text(119, 51, "Lineup Clue Board", 38, bold=True)
        if self.game.won:
            message = "You found the only order that fits all five clues!"
        elif self.game.selected is not None:
            name = self.game.order[self.game.selected]
            message = f"{name} selected. Pick a second tile to swap."
        else:
            message = "Click two tiles to swap them and satisfy all five clues."
        self._text(120, 91, message, 18, color=MUTED)
        self._text(635, 68, f"Moves  {self.game.moves}", 17, bold=True, center=True)
        self._button("Undo", 699, 45, 112, enabled=bool(self.game.moves))
        self._button("Restart", 825, 45, 131)

    def _button(self, label, x, y, w, *, enabled=True):
        if enabled:
            self.targets[label] = (x, y, x+w, y+44)
        edge = INK if enabled else "#c9c8c3"
        ink = INK if enabled else "#999faa"
        fill = YELLOW if label == "Restart" else WHITE
        if enabled and self.hover == label:
            fill = "#ffbd37" if label == "Restart" else "#fff2cc"
        if enabled:
            self._box(x, y+3, w, 44, 14, edge, edge)
        self._box(x, y, w, 44, 14, fill, edge)
        cx, cy = x+27, y+22
        if label == "Undo":
            self._line(cx-8, cy-4, cx+9, cy-4, cx+9, cy+7, cx+2, cy+7,
                       color=ink, smooth=True, width=2.5)
            self._line(cx-3, cy-9, cx-8, cy-4, cx-3, cy+1, color=ink, width=2.5)
        elif label == "Restart":
            self.create_arc(*self._at(cx-9, cy-9, cx+9, cy+9), start=165, extent=302,
                            style="arc", outline=ink, width=2.5*self.s)
            self._line(cx-9, cy-9, cx-9, cy-2, cx-2, cy-2, color=ink, width=2.5)
        else:
            self._text(x+w/2, cy, label, 17, center=True, bold=True)
            return
        self._text(x+46, cy, label, 17, bold=True, color=ink)

    def _card(self, index, name):
        x, y = LEFT + index * STRIDE, TOP
        mid = x + CARD_W / 2
        tags = ("card", name)
        selected = self.game.selected == index
        related = isinstance(self.hover, Clue) and name in self.hover.tiles
        if selected or related:
            y -= 9
        elif name == self.hover:
            y -= 4
        if not self.game.won:
            self.targets[name] = (x, y, x+CARD_W, TOP+CARD_H)
        edge = GREEN if selected else "#5063ae" if related else INK
        self._box(x, y+5, CARD_W, CARD_H, 20, edge, edge, tags=tags)
        self._box(x, y, CARD_W, CARD_H, 20, TINTS[name], edge,
                  width=4 if selected or related else 2, tags=tags)
        number = (*tags, f"slot{index}")
        self._circle(x+22, y+22, 12, edge if selected else WHITE, tags=number)
        self._text(x+22, y+22, str(index+1), 14, center=True,
                   color=WHITE if selected else INK, bold=True, tags=number)
        self._art(name, mid, y+84, 103, tags=tags)
        self._text(mid, y+156, name, 22, center=True, bold=True, tags=tags)

    def _clue_header(self, count):
        if self.counts:
            self._text(74, 379, "How the clues work", 23, bold=True)
            self._text(74, 408, "Start with 6! = 720 possible orders. Apply each clue in turn.",
                       17, color=MUTED)
            self._button("Back to clues", 757, 369, 170)
            return
        if self.game.won:
            self._art("Star", 94, 392, 42)
            self._text(130, 392, "Perfect lineup!", 28, color=GREEN, bold=True)
            self._button("How the clues work", 699, 369, 228)
            return
        # Checklist icon
        for y in (382, 393, 404):
            self._line(74, y-1, 77, y+2, 82, y-4, color=GREEN, width=2.5)
            self._line(89, y, 101, y, width=2.5)
        self._text(116, 392, "Clues", 26, bold=True)
        for i in range(len(CLUES)):
            self._box(691+24*i, 387, 19, 10, 5, GREEN if i < count else "#e5e6e4")
        self._text(826, 392, f"{count} of {len(CLUES)} met", 18, bold=True)

    def _clues(self):
        results = self.game.results
        self._box(LEFT, 359, 912, 345, 22, INK, INK)
        self._box(LEFT, 355, 912, 345, 22, WHITE, INK)
        self._clue_header(sum(results))
        self._line(LEFT, ROWS_Y, WIDTH-LEFT, ROWS_Y, color="#d7dad9", width=1.5)
        for i, (clue, passed) in enumerate(zip(CLUES, results)):
            y = ROWS_Y + (i + 0.5) * ROW_H
            self.targets[clue] = (LEFT+6, y-27, WIDTH-LEFT-6, y+27)
            if self.hover == clue:
                self._box(57, y-22, 886, 44, 12, "#edf1ff")
            if i:
                self._line(74, y-27, 926, y-27, color="#e3e4df", width=1)
            if self.counts:
                self._text(86, y, str(i+1), 18, bold=True, center=True)
                self._text(116, y, clue.text, 19)
                self._text(774, y, str(self.counts[i]), 18, center=True, color=MUTED)
                self._line(809, y, 838, y, color=MUTED)
                self._line(831, y-6, 838, y, 831, y+6, color=MUTED)
                self._box(858, y-17, 68, 34, 12, "#d9f5e3")
                self._text(892, y, str(self.counts[i+1]), 19, center=True,
                           bold=True, color=GREEN)
                continue
            if passed:
                self._circle(86, y, 11, GREEN)
                self._line(81, y, 85, y+4, 92, y-4, color=WHITE, width=2.5)
            else:
                self._circle(86, y, 10, WHITE, "#a4adb7")
            self._text(116, y, clue.text, 19, color=GREEN if passed else INK)
            for j, name in enumerate(clue.tiles):
                self._art(name, 868 + 44*j, y, 32)

    def _target(self, event):
        x = (event.x - self.dx) / self.s
        y = (event.y - self.dy) / self.s
        for key, (x1, y1, x2, y2) in self.targets.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                return key
        return None

    def _set_hover(self, target):
        if target != self.hover and self._animation is None:
            self.hover = target
            self.configure(cursor="hand2" if isinstance(target, str) else "")
            self.redraw()

    def _motion(self, event):
        self._set_hover(self._target(event))

    def _click(self, event):
        self.focus_set()
        target = self._target(event)
        # During a swap the hitboxes already refer to the destination slots.
        if self._animation is not None and target in START:
            return
        self._act(target)

    def _key(self, event):
        key = event.keysym.lower()
        # On Windows the key symbol depends on the keyboard language. The
        # virtual key codes for the Latin shortcut keys stay the same.
        if self.tk.call("tk", "windowingsystem") == "win32" and 65 <= event.keycode <= 90:
            key = chr(event.keycode).lower()
        if key == "backspace" or (key == "z" and event.state & 0x0004):
            self._act("Undo")
        elif event.char and event.char in "123456":
            self._act(self.game.order[int(event.char) - 1])
        elif key == "h" and self.game.won:
            self._act("Back to clues" if self.counts else "How the clues work")
        elif key == "escape" and self.counts:
            self._act("Back to clues")
        elif key == "escape" and self.game.selected is not None:
            self._act(self.game.order[self.game.selected])
        elif key in ("r", "f2"):
            self._act("Restart")

    def _act(self, target):
        swap = None
        if target == "Undo":
            swap = self.game.undo()
        elif target == "Restart":
            self.game.restart()
        elif target == "How the clues work" and self.game.won:
            self.counts, _ = analyze()
        elif target == "Back to clues":
            self.counts = ()
        elif target in START and not self.game.won:
            swap = self.game.choose(self.game.order.index(target))
        else:
            return
        if not self.game.won:
            self.counts = ()
        self.hover = None
        self.configure(cursor="")
        self.redraw()
        if swap:
            self._animate_swap(*swap)

    def _animate_swap(self, first, second):
        """Slide the two cards on opposite arcs toward their new slots."""
        back, front = self.game.order[first], self.game.order[second]
        self.tag_raise(back)
        self.tag_raise(front)
        for slot in (first, second):
            self.itemconfigure(f"slot{slot}", state="hidden")
        distance = (first - second) * STRIDE * self.s
        started = monotonic()

        def frame(last_x=0, last_y=0):
            t = (monotonic() - started) / 0.26
            if t >= 1:
                self._animation = None
                self.redraw()
                if self.game.won:
                    self._celebrate()
                return
            ease = t * t * (3 - 2 * t)
            x = distance * (1 - ease)
            y = -22 * self.s * 4 * t * (1 - t)
            self.move(front, x - last_x, y - last_y)
            self.move(back, last_x - x, last_y - y)
            self._animation = self.after(15, frame, x, y)

        frame()

    def _celebrate(self):
        """Two short confetti bursts, leaving the solution visible."""
        colors = ("#ff7362", "#20ac82", "#9268de", "#f3ac1c", "#5486e6")
        started = monotonic()

        def frame():
            t = (monotonic() - started) / 0.95
            self.delete("confetti")
            if t >= 1:
                self._animation = None
                return
            for side in (-1, 1):
                for i in range(24):
                    x = WIDTH/2 + side * (470 - t * (80 + 71 * (i % 7)))
                    y = 353 - (340 + (i * 97) % 550) * t + 850 * t**2
                    angle = i + 12 * t
                    dx, dy = 5 * cos(angle), 5 * sin(angle)
                    self.create_line(*self._at(x-dx, y-dy, x+dx, y+dy),
                                     width=4*self.s, fill=colors[i % len(colors)],
                                     capstyle="round", tags="confetti")
            self._animation = self.after(20, frame)

        frame()
