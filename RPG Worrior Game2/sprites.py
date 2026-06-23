"""
sprites.py
----------
Every character on screen is drawn with plain tkinter Canvas shapes
(rectangles, ovals, polygons, arcs) - no image files needed, which keeps
the whole project self-contained and offline-friendly.

OOP CONCEPTS ON DISPLAY HERE:
- ABSTRACTION: Sprite defines *what* every drawable thing can do
  (draw, move, flash, clear) without saying *how* each one looks.
- INHERITANCE + POLYMORPHISM: WarriorSprite, MageSprite, GoblinSprite, etc.
  all override draw() differently. gui.py never asks "what kind of sprite
  is this" - it just calls sprite.draw(canvas) and the right shape appears.
- TEMPLATE METHOD: HumanoidSprite implements the shared body/head/legs
  layout once, then calls self.draw_accessories(...), a "hook" that each
  two-legged subclass (Warrior/Archer/Goblin/Orc) overrides to add its own
  weapon, helmet, ears, etc.
"""

from abc import ABC, abstractmethod
from theme import Theme


class Sprite(ABC):
    """Abstract base class for anything drawable in the battle arena."""

    def __init__(self, x, y, facing=1, scale=1.0):
        self.x = x
        self.y = y
        self.facing = facing      # 1 = facing right, -1 = facing left
        self.scale = scale
        self.ids = []              # canvas item ids that belong to this sprite

    def _add(self, item_id):
        self.ids.append(item_id)
        return item_id

    def clear(self, canvas):
        for item_id in self.ids:
            canvas.delete(item_id)
        self.ids = []

    @abstractmethod
    def draw(self, canvas):
        """Create this sprite's shapes on the canvas at (self.x, self.y)."""
        raise NotImplementedError

    def move_to(self, canvas, x, y):
        dx, dy = x - self.x, y - self.y
        for item_id in self.ids:
            canvas.move(item_id, dx, dy)
        self.x, self.y = x, y

    def set_color(self, canvas, color):
        """Recolor every shape (used for the 'hit flash' effect)."""
        for item_id in self.ids:
            try:
                canvas.itemconfig(item_id, fill=color)
            except Exception:
                pass

    def restore_colors(self, canvas):
        """Undo set_color() by simply re-drawing the sprite from scratch."""
        self.clear(canvas)
        self.draw(canvas)


class HumanoidSprite(Sprite):
    """Shared two-legged body template used by Warrior, Archer, Goblin, Orc."""

    skin = "#e0ac69"
    outfit = "#888888"
    outfit2 = "#666666"

    def draw(self, canvas):
        self.clear(canvas)
        x, y, s = self.x, self.y, self.scale

        # legs
        self._add(canvas.create_rectangle(x - 10 * s, y - 30 * s, x - 2 * s, y,
                                           fill=self.outfit2, outline="black"))
        self._add(canvas.create_rectangle(x + 2 * s, y - 30 * s, x + 10 * s, y,
                                           fill=self.outfit2, outline="black"))
        # torso
        self._add(canvas.create_rectangle(x - 14 * s, y - 65 * s, x + 14 * s, y - 28 * s,
                                           fill=self.outfit, outline="black"))
        # arms
        self._add(canvas.create_rectangle(x - 20 * s, y - 62 * s, x - 13 * s, y - 33 * s,
                                           fill=self.skin, outline="black"))
        self._add(canvas.create_rectangle(x + 13 * s, y - 62 * s, x + 20 * s, y - 33 * s,
                                           fill=self.skin, outline="black"))
        # head
        self._add(canvas.create_oval(x - 10 * s, y - 90 * s, x + 10 * s, y - 66 * s,
                                      fill=self.skin, outline="black"))

        self.draw_accessories(canvas, x, y, s, self.facing)

    def draw_accessories(self, canvas, x, y, s, f):
        """Hook method - subclasses add weapons/helmets/ears/etc. here."""
        pass


# --------------------------------------------------------------------------
# Heroes
# --------------------------------------------------------------------------

class WarriorSprite(HumanoidSprite):
    skin = "#e0ac69"
    outfit = "#7c8a9a"     # steel armor
    outfit2 = "#4a5560"

    def draw_accessories(self, canvas, x, y, s, f):
        # helmet (flat-bottom dome over the head)
        self._add(canvas.create_arc(x - 11 * s, y - 95 * s, x + 11 * s, y - 73 * s,
                                     start=0, extent=180, style="chord",
                                     fill="#9aa6b3", outline="black"))
        # shield on the back arm
        self._add(canvas.create_oval(x - 30 * s * f, y - 60 * s, x - 16 * s * f, y - 30 * s,
                                      fill="#b8860b", outline="black"))
        # sword on the front arm
        self._add(canvas.create_line(x + 16 * s * f, y - 50 * s, x + 36 * s * f, y - 86 * s,
                                      fill="#dcdcdc", width=max(2, int(4 * s))))
        self._add(canvas.create_polygon(
            x + 36 * s * f, y - 86 * s, x + 31 * s * f, y - 79 * s, x + 41 * s * f, y - 79 * s,
            fill=Theme.ACCENT_GOLD, outline="black"))


class ArcherSprite(HumanoidSprite):
    skin = "#e0ac69"
    outfit = "#4e7a3d"
    outfit2 = "#33531f"

    def draw_accessories(self, canvas, x, y, s, f):
        # hood
        self._add(canvas.create_arc(x - 11 * s, y - 95 * s, x + 11 * s, y - 73 * s,
                                     start=0, extent=180, style="chord",
                                     fill="#2f4d22", outline="black"))
        # bow (just the arc outline)
        self._add(canvas.create_arc(x + 14 * s * f, y - 78 * s, x + 32 * s * f, y - 34 * s,
                                     start=255, extent=210, style="arc",
                                     outline="#7a5230", width=3))
        self._add(canvas.create_line(x + 22 * s * f, y - 74 * s, x + 22 * s * f, y - 38 * s,
                                      fill="white", width=1))
        # quiver on the back
        self._add(canvas.create_rectangle(x - 22 * s * f, y - 60 * s, x - 15 * s * f, y - 40 * s,
                                           fill="#5a3a22", outline="black"))


class GoblinSprite(HumanoidSprite):
    skin = "#6fae4a"
    outfit = "#5a4632"
    outfit2 = "#473822"

    def draw_accessories(self, canvas, x, y, s, f):
        # pointy ears
        self._add(canvas.create_polygon(x - 10 * s, y - 82 * s, x - 20 * s, y - 90 * s, x - 6 * s, y - 76 * s,
                                         fill=self.skin, outline="black"))
        self._add(canvas.create_polygon(x + 10 * s, y - 82 * s, x + 20 * s, y - 90 * s, x + 6 * s, y - 76 * s,
                                         fill=self.skin, outline="black"))
        # crude club
        self._add(canvas.create_rectangle(x + 14 * s * f, y - 50 * s, x + 30 * s * f, y - 44 * s,
                                           fill="#5a3a22", outline="black"))


class OrcSprite(HumanoidSprite):
    skin = "#7a9b5e"
    outfit = "#5b4630"
    outfit2 = "#40331f"

    def draw_accessories(self, canvas, x, y, s, f):
        # tusks
        self._add(canvas.create_polygon(x - 6 * s, y - 70 * s, x - 9 * s, y - 63 * s, x - 3 * s, y - 64 * s,
                                         fill="white", outline="black"))
        self._add(canvas.create_polygon(x + 6 * s, y - 70 * s, x + 9 * s, y - 63 * s, x + 3 * s, y - 64 * s,
                                         fill="white", outline="black"))
        # big club
        self._add(canvas.create_rectangle(x + 16 * s * f, y - 58 * s, x + 23 * s * f, y - 18 * s,
                                           fill="#5a3a22", outline="black"))
        self._add(canvas.create_oval(x + 11 * s * f, y - 26 * s, x + 30 * s * f, y - 10 * s,
                                      fill="#3a2a18", outline="black"))


class MageSprite(Sprite):
    """Robed spellcaster - shaped differently enough from a Humanoid that it
    gets its own draw() instead of using the template-method hook."""

    def draw(self, canvas):
        self.clear(canvas)
        x, y, s, f = self.x, self.y, self.scale, self.facing

        # robe (trapezoid)
        self._add(canvas.create_polygon(
            x - 8 * s, y - 60 * s, x + 8 * s, y - 60 * s, x + 18 * s, y, x - 18 * s, y,
            fill="#5b3a8e", outline="black"))
        # belt
        self._add(canvas.create_rectangle(x - 9 * s, y - 38 * s, x + 9 * s, y - 32 * s,
                                           fill=Theme.ACCENT_GOLD, outline="black"))
        # arm holding staff
        self._add(canvas.create_rectangle(x + 8 * s * f, y - 58 * s, x + 16 * s * f, y - 36 * s,
                                           fill="#5b3a8e", outline="black"))
        # head
        self._add(canvas.create_oval(x - 9 * s, y - 82 * s, x + 9 * s, y - 60 * s,
                                      fill="#e0ac69", outline="black"))
        # pointy hat
        self._add(canvas.create_polygon(x - 13 * s, y - 78 * s, x + 13 * s, y - 78 * s, x, y - 112 * s,
                                         fill="#3d2a6b", outline="black"))
        self._add(canvas.create_oval(x - 14 * s, y - 81 * s, x + 14 * s, y - 75 * s,
                                      fill="#3d2a6b", outline="black"))
        # staff with glowing orb
        self._add(canvas.create_line(x + 16 * s * f, y - 70 * s, x + 26 * s * f, y - 8 * s,
                                      fill="#7a5230", width=max(2, int(4 * s))))
        self._add(canvas.create_oval(x + 18 * s * f, y - 84 * s, x + 32 * s * f, y - 70 * s,
                                      fill=Theme.MANA_BLUE, outline="black"))


# --------------------------------------------------------------------------
# Boss monster
# --------------------------------------------------------------------------

class DragonSprite(Sprite):
    """Fully custom - dragons don't fit the two-legged humanoid template."""

    def draw(self, canvas):
        self.clear(canvas)
        x, y, s, f = self.x, self.y, self.scale, self.facing
        body = "#c0392b"
        wing_back = "#922b21"
        wing_front = "#e74c3c"

        # tail
        self._add(canvas.create_line(x - 26 * s * f, y - 22 * s, x - 55 * s * f, y - 4 * s,
                                      fill=body, width=max(3, int(8 * s)), capstyle="round"))
        # back wing
        self._add(canvas.create_polygon(
            x - 4 * s * f, y - 60 * s, x - 42 * s * f, y - 98 * s, x - 4 * s * f, y - 38 * s,
            fill=wing_back, outline="black"))
        # legs
        self._add(canvas.create_rectangle(x - 16 * s, y - 22 * s, x - 5 * s, y,
                                           fill=wing_back, outline="black"))
        self._add(canvas.create_rectangle(x + 5 * s, y - 22 * s, x + 16 * s, y,
                                           fill=wing_back, outline="black"))
        # body
        self._add(canvas.create_oval(x - 30 * s, y - 70 * s, x + 26 * s, y - 14 * s,
                                      fill=body, outline="black"))
        # belly plates
        self._add(canvas.create_oval(x - 18 * s, y - 45 * s, x + 14 * s, y - 16 * s,
                                      fill="#e8c170", outline=""))
        # front wing
        self._add(canvas.create_polygon(
            x + 4 * s * f, y - 60 * s, x + 46 * s * f, y - 100 * s, x + 4 * s * f, y - 38 * s,
            fill=wing_front, outline="black"))
        # neck + head
        self._add(canvas.create_oval(x + 16 * s * f, y - 92 * s, x + 42 * s * f, y - 66 * s,
                                      fill=body, outline="black"))
        # horns
        self._add(canvas.create_polygon(
            x + 22 * s * f, y - 90 * s, x + 17 * s * f, y - 104 * s, x + 27 * s * f, y - 90 * s,
            fill=Theme.ACCENT_GOLD, outline="black"))
        self._add(canvas.create_polygon(
            x + 32 * s * f, y - 90 * s, x + 30 * s * f, y - 104 * s, x + 37 * s * f, y - 90 * s,
            fill=Theme.ACCENT_GOLD, outline="black"))
        # eye
        self._add(canvas.create_oval(x + 33 * s * f, y - 82 * s, x + 37 * s * f, y - 78 * s,
                                      fill="yellow", outline="black"))


PLAYER_SPRITES = {
    "Warrior": WarriorSprite,
    "Mage": MageSprite,
    "Archer": ArcherSprite,
}

ENEMY_SPRITES = {
    "Goblin": GoblinSprite,
    "Orc": OrcSprite,
    "Dragon": DragonSprite,
}
