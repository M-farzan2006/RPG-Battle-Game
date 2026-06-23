import tkinter as tk
from gui import GameGUI

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("800x650")
    game = GameGUI(root)
    root.mainloop()
