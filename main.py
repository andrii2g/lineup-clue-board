"""Launch Lineup Clue Board with python main.py."""

import tkinter as tk

from ui import HEIGHT, WIDTH, Board


def main():
    root = tk.Tk()
    root.title("Lineup Clue Board")
    scale = min(1.0, root.winfo_screenwidth() * 0.95 / WIDTH,
                root.winfo_screenheight() * 0.86 / HEIGHT)
    root.geometry(f"{int(WIDTH * scale)}x{int(HEIGHT * scale)}")
    root.minsize(700, 520)
    Board(root).pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
