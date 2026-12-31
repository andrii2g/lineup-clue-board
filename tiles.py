"""Original tile illustrations, drawn in a 100 × 100 coordinate system."""

from math import cos, pi, sin
from tkinter import Canvas


INK = "#263449"
GOLD = "#ffcb45"
CORAL = "#ff7566"


class _Art:
    def __init__(self, canvas, cx, cy, size, tags):
        self.canvas = canvas
        self.scale = size / 100
        self.origin = cx - size / 2, cy - size / 2
        self.tags = tags

    def coords(self, *points):
        return [self.origin[i % 2] + v * self.scale for i, v in enumerate(points)]

    def shape(self, color, *points, outline=INK, smooth=False, width=2.4):
        self.canvas.create_polygon(
            self.coords(*points), fill=color, outline=outline, tags=self.tags,
            smooth=smooth, width=width * self.scale, joinstyle="round",
        )

    def line(self, *points, color=INK, width=2.4):
        self.canvas.create_line(
            self.coords(*points), fill=color, tags=self.tags, smooth=True,
            width=width * self.scale, capstyle="round", joinstyle="round",
        )

    def oval(self, color, x, y, rx, ry, outline=""):
        self.canvas.create_oval(
            self.coords(x - rx, y - ry, x + rx, y + ry), fill=color,
            outline=outline, tags=self.tags, width=2.4 * self.scale,
        )

    def glint(self, x, y, r, color=INK):
        d = r * 0.27
        self.shape(color, x, y-r, x+d, y-d, x+r, y, x+d, y+d,
                   x, y+r, x-d, y+d, x-r, y, x-d, y-d, outline="")

    def smile(self, x, y):
        for side in (-1, 1):
            self.oval(INK, x + side * 11, y, 2.2, 3.6)
            self.oval("#ff998d", x + side * 17, y + 6, 4, 2.5)
        self.line(x-5, y+5, x, y+12, x+5, y+5)


def _kite(a):
    a.line(35, 70, 33, 93, 54, 84, 68, 76, 73, 96)
    for x, y in [(42, 86), (66, 82)]:
        a.shape(CORAL, x+2, y-9, x, y, x+9, y-5, width=1.8)
        a.shape(CORAL, x-2, y+9, x, y, x-9, y+5, width=1.8)
    a.shape(GOLD, 20, 12, 69, 4, 90, 45, 35, 72)
    a.shape(CORAL, 20, 12, 56, 29, 35, 72)
    a.shape(CORAL, 69, 4, 90, 45, 56, 29)
    a.line(34, 15, 52, 12, color="#fff7ca", width=3)
    a.line(26, 24, 29, 35, color="#ffb6a2", width=3)
    a.line(6, 42, 15, 46)
    a.line(9, 54, 21, 59)
    a.glint(88, 15, 7)
    a.glint(84, 66, 5)


def _leaf(a):
    # The shaded side follows the same Bezier curve as the blade's outer edge.
    edge = (94, 56, 72, 92, 18, 81)
    blade = (18, 81, 9, 42, 26, 21, 60, 17, 71, 15, 82, 11, 87, 7, *edge)
    a.shape("#86dc88", *blade, smooth="raw", outline="")
    a.shape("#49bc84", 18, 81, 46, 48, 71, 39, 87, 7,
            *edge, smooth="raw", outline="")
    a.shape("", *blade, smooth="raw")
    a.line(8, 92, 39, 56, 62, 39, 74, 26, width=3)
    a.line(30, 68, 28, 55, 32, 45)
    a.line(46, 53, 44, 41, 49, 31)
    a.line(39, 59, 53, 62, 63, 58)
    a.line(56, 43, 66, 46, 74, 42)
    a.line(26, 41, 31, 33, 40, 29, color="#d2ffbd", width=3)
    a.glint(15, 20, 9)
    a.glint(31, 9, 4)
    a.glint(84, 82, 7)


def _sun(a):
    rays = []
    for i in range(24):
        angle = i * pi / 12
        r = 32 if i % 2 else 47
        rays.extend((50 + r * cos(angle), 50 + r * sin(angle)))
    a.shape("#ff9d39", *rays)
    a.oval("#ffdb50", 50, 50, 30, 30, INK)
    a.line(29, 39, 33, 31, 43, 28, color="#fff6bc", width=4)
    a.smile(50, 49)


def _bell(a):
    a.oval("#f39738", 50, 84, 10, 10, INK)
    a.oval(CORAL, 50, 15, 10, 10, INK)
    a.line(46, 13, 47, 11, 50, 10, color="#ffd7ba", width=2)
    a.shape(GOLD, 12, 73, 35, 54, 12, 19, 50, 19,
            88, 19, 65, 54, 88, 73, 66, 79, 34, 79, 12, 73, smooth="raw")
    a.shape("#f59b35", 56, 23, 79, 29, 65, 53, 82, 70,
            78, 70, 74, 70, 66, 70, 66, 47, 68, 33, 56, 23,
            smooth="raw", outline="")
    a.line(32, 46, 33, 32, 44, 29, color="#fff6bc", width=4)
    a.shape("#ffdc64", 10, 72, 10, 68, 15, 67, 85, 67, 90, 68,
            90, 81, 85, 82, 15, 82, 10, 81, 10, 72, smooth=True)
    a.line(18, 73, 31, 73, color="#fff6bc", width=3)
    for x, direction in [(14, -1), (86, 1)]:
        a.line(x, 34, x + direction * 7, 25)
        a.line(x, 45, x + direction * 9, 42)


def _moon(a):
    edge = (89, 77, 71, 91, 52, 93, 33, 94, 14, 83, 9, 57)
    moon = (55, 6, 35, 31, 59, 70, 93, 52, *edge, 3, 28, 28, 0, 55, 6)
    a.shape("#94aeff", *moon, smooth="raw", outline="")
    a.shape("#7087e5", 9, 57, 31, 91, 72, 89, 93, 52, *edge, smooth="raw", outline="")
    a.shape("", *moon, smooth="raw")
    a.line(17, 38, 20, 26, 33, 19, color="#d7e6ff", width=4)
    a.line(20, 50, 24, 56, 29, 50)
    a.line(39, 50, 44, 56, 48, 50)
    a.line(30, 59, 34, 64, 38, 59)
    a.oval("#ffacd0", 21, 59, 4, 2.5)
    a.oval("#ffacd0", 47, 59, 4, 2.5)
    a.shape(GOLD, 76, 9, 80, 21, 91, 25, 80, 29, 76, 41,
            72, 29, 61, 25, 72, 21, width=2)
    a.glint(60, 38, 5)
    a.glint(92, 8, 4)


def _star(a):
    a.shape("#bc96fa", 42, 13, 47, 3, 53, 3, 58, 13, 67, 30,
            87, 33, 97, 35, 97, 42, 89, 49, 75, 63,
            79, 83, 80, 94, 73, 95, 63, 89, 50, 82,
            37, 89, 27, 95, 20, 94, 21, 83, 25, 63,
            11, 49, 3, 42, 3, 35, 13, 33, 33, 30, smooth=True)
    a.shape("#9a74e8", 23, 90, 67, 70, 94, 38, 93, 43, 72, 62,
            79, 96, 69, 91, 50, 80, 24, 94, smooth=True, outline="")
    a.line(14, 40, 24, 38, color="#f3dcff", width=4)
    a.line(42, 29, 49, 15, color="#f3dcff", width=4)
    a.smile(50, 52)
    a.glint(16, 16, 8)
    a.glint(87, 20, 6)


_DRAW = {"Kite": _kite, "Leaf": _leaf, "Sun": _sun,
         "Bell": _bell, "Moon": _moon, "Star": _star}


def draw_tile(canvas: Canvas, name: str, cx: float, cy: float, size: float, *, tags=()):
    """Draw one symbol centered at (cx, cy), tagging all of its canvas items."""
    _DRAW[name](_Art(canvas, cx, cy, size, tags))
