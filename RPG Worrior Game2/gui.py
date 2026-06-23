"""
gui.py
------
All screens for the RPG Battle Arena, built with tkinter Canvas so every
screen can have a themed gradient background and hand-drawn sprites
instead of plain grey widgets.

Design notes:
- GameGUI never decides game RULES (who wins, how much damage a hit does -
  that all lives in battle.py / characters.py / enemies.py). It only reads
  state from those objects and draws it. That separation means you could
  swap this whole file for a different GUI framework (or a text console)
  without touching the game logic at all.
- self.busy is a simple lock so a player can't spam-click Attack while an
  animation is still playing and desync the turn order.
"""

import tkinter as tk
from tkinter import messagebox
import random

from characters import Warrior, Mage, Archer
from enemies import create_enemy
from battle import Battle
from theme import Theme
from effects import Effects
from sprites import PLAYER_SPRITES, ENEMY_SPRITES, GoblinSprite

WIN_W, WIN_H = 800, 650
PLAYER_X, ENEMY_X = 180, 620
FEET_Y = 400
LUNGE_DX = 300


class GameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("RPG Battle Arena")
        self.root.configure(bg=Theme.BG_DARK)
        self.root.resizable(False, False)

        self.player = None
        self.enemy = None
        self.battle = None
        self.busy = False          # blocks double-clicks mid-animation

        self.main_menu()

    # ==================================================================
    # SHARED HELPERS
    # ==================================================================
    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def new_canvas(self):
        canvas = tk.Canvas(self.root, width=WIN_W, height=WIN_H, highlightthickness=0,
                            bg=Theme.BG_DARK)
        canvas.pack()
        return canvas

    def draw_gradient(self, canvas, w, h, color1, color2, bands=40):
        """Cheap vertical gradient made of thin rectangles - no image files."""
        c1 = self.root.winfo_rgb(color1)
        c2 = self.root.winfo_rgb(color2)
        for i in range(bands):
            t = i / bands
            r = int((c1[0] + (c2[0] - c1[0]) * t)) >> 8
            g = int((c1[1] + (c2[1] - c1[1]) * t)) >> 8
            b = int((c1[2] + (c2[2] - c1[2]) * t)) >> 8
            color = f"#{r:02x}{g:02x}{b:02x}"
            y0 = h * i / bands
            y1 = h * (i + 1) / bands
            canvas.create_rectangle(0, y0, w, y1, fill=color, outline="")

    def styled_button(self, canvas, x, y, text, command, width=220, height=50, color=None):
        """A themed clickable button drawn straight on the canvas, with a
        hover highlight. Returns (rect_id, label_id) so callers can restyle
        it later (e.g. to grey it out while an animation plays)."""
        color = color or Theme.ACCENT_GOLD
        rect = canvas.create_rectangle(x - width / 2, y - height / 2, x + width / 2, y + height / 2,
                                        fill=Theme.PANEL_LIGHT, outline=color, width=2)
        label = canvas.create_text(x, y, text=text, font=Theme.FONT_BTN, fill=Theme.TEXT_LIGHT)

        def on_enter(_e):
            canvas.itemconfig(rect, fill=color)
            canvas.itemconfig(label, fill=Theme.BG_DARK)

        def on_leave(_e):
            canvas.itemconfig(rect, fill=Theme.PANEL_LIGHT)
            canvas.itemconfig(label, fill=Theme.TEXT_LIGHT)

        def on_click(_e):
            command()

        for item in (rect, label):
            canvas.tag_bind(item, "<Enter>", on_enter)
            canvas.tag_bind(item, "<Leave>", on_leave)
            canvas.tag_bind(item, "<Button-1>", on_click)

        return rect, label

    # ==================================================================
    # MAIN MENU
    # ==================================================================
    def main_menu(self):
        self.clear()
        canvas = self.new_canvas()
        self.draw_gradient(canvas, WIN_W, WIN_H, Theme.BG_DARK, Theme.BG_DARK2)

        canvas.create_text(400, 90, text="\u2694", font=("Arial", 42), fill=Theme.ACCENT_GOLD)
        canvas.create_text(402, 172, text="RPG BATTLE ARENA", font=Theme.FONT_TITLE, fill="#000000")
        canvas.create_text(400, 170, text="RPG BATTLE ARENA", font=Theme.FONT_TITLE, fill=Theme.ACCENT_GOLD)
        canvas.create_text(400, 210, text="A turn-based duel of heroes and monsters",
                            font=Theme.FONT_BODY, fill=Theme.TEXT_MUTED)

        self.styled_button(canvas, 400, 340, "Start Game", self.character_select)
        self.styled_button(canvas, 400, 410, "Exit", self.root.quit, color=Theme.ACCENT_RED)

    # ==================================================================
    # CHARACTER SELECT
    # ==================================================================
    def character_select(self):
        self.clear()
        canvas = self.new_canvas()
        self.draw_gradient(canvas, WIN_W, WIN_H, Theme.BG_DARK2, Theme.PANEL)

        canvas.create_text(400, 50, text="CHOOSE YOUR HERO", font=Theme.FONT_HEADING, fill=Theme.ACCENT_GOLD)

        choices = [
            ("warrior", "Warrior", "Tough melee fighter.\nPower Strike grows\nwith banked rage.", 160),
            ("mage", "Mage", "Glass-cannon caster.\nFireball costs mana -\nuse it wisely.", 400),
            ("archer", "Archer", "Swift ranger.\nDouble Shot fires\ntwo arrows at once.", 640),
        ]

        for key, name, blurb, x in choices:
            canvas.create_rectangle(x - 110, 110, x + 110, 390, fill=Theme.PANEL_LIGHT,
                                     outline=Theme.ACCENT_GOLD, width=2)
            sprite_cls = PLAYER_SPRITES[name]
            preview = sprite_cls(x, 290, facing=1, scale=1.1)
            preview.draw(canvas)
            canvas.create_text(x, 325, text=name, font=Theme.FONT_BODY_B, fill=Theme.TEXT_LIGHT)
            canvas.create_text(x, 360, text=blurb, font=Theme.FONT_SMALL, fill=Theme.TEXT_MUTED,
                                justify="center")
            self.styled_button(canvas, x, 430, "Select", lambda c=key: self.start_game(c),
                                width=140, height=40)

        self.styled_button(canvas, 400, 580, "Back", self.main_menu, width=140, height=40,
                            color=Theme.TEXT_MUTED)

    # ==================================================================
    # START A NEW BATTLE
    # ==================================================================
    def start_game(self, choice):
        if choice == "warrior":
            self.player = Warrior("Warrior", 120, 20)
        elif choice == "mage":
            self.player = Mage("Mage", 90, 25)
        else:
            self.player = Archer("Archer", 100, 18)

        self.enemy = create_enemy(level=random.randint(1, 3))
        self.battle = Battle(self.player, self.enemy)
        self.busy = False

        self.battle_screen()

    def special_label(self):
        if isinstance(self.player, Warrior):
            return "Power Strike"
        if isinstance(self.player, Mage):
            return "Fireball (40 MP)"
        return "Double Shot"

    # ==================================================================
    # BATTLE SCREEN
    # ==================================================================
    def battle_screen(self):
        self.clear()
        self.canvas = self.new_canvas()
        canvas = self.canvas

        self.draw_gradient(canvas, WIN_W, 400, Theme.ARENA_TOP, Theme.ARENA_BOTTOM)
        canvas.create_rectangle(0, 400, WIN_W, WIN_H, fill=Theme.PANEL, outline="")
        canvas.create_rectangle(0, 400, WIN_W, 432, fill=Theme.GROUND, outline="")
        canvas.create_line(0, 400, WIN_W, 400, fill=Theme.GROUND_LINE, width=2)

        # ---- sprites ----
        player_cls = PLAYER_SPRITES[type(self.player).__name__]
        self.player_sprite = player_cls(PLAYER_X, FEET_Y, facing=1, scale=1.3)
        self.player_sprite.draw(canvas)

        enemy_cls = ENEMY_SPRITES.get(type(self.enemy).__name__, GoblinSprite)
        enemy_scale = 1.7 if type(self.enemy).__name__ == "Dragon" else 1.3
        self.enemy_sprite = enemy_cls(ENEMY_X, FEET_Y, facing=-1, scale=enemy_scale)
        self.enemy_sprite.draw(canvas)

        # ---- nameplates ----
        canvas.create_text(180, 100, text=self.player.name, font=Theme.FONT_BODY_B, fill=Theme.TEXT_LIGHT)
        canvas.create_text(620, 100, text=self.enemy.name, font=Theme.FONT_BODY_B, fill=Theme.TEXT_LIGHT)

        # ---- HP bars ----
        canvas.create_rectangle(60, 118, 300, 138, fill=Theme.HP_BG, outline="black")
        self.player_hp_bar = canvas.create_rectangle(60, 118, 300, 138, fill=Theme.HP_GREEN, outline="")
        self.player_hp_text = canvas.create_text(180, 128, text="", font=Theme.FONT_SMALL, fill="white")

        canvas.create_rectangle(500, 118, 740, 138, fill=Theme.HP_BG, outline="black")
        self.enemy_hp_bar = canvas.create_rectangle(500, 118, 740, 138, fill=Theme.HP_GREEN, outline="")
        self.enemy_hp_text = canvas.create_text(620, 128, text="", font=Theme.FONT_SMALL, fill="white")

        # ---- resource bar (mana / rage), only for classes that have one ----
        self.player_res_bar = None
        self.res_x0 = None
        if isinstance(self.player, Mage):
            canvas.create_text(60, 148, text="MP", anchor="w", font=Theme.FONT_SMALL, fill=Theme.MANA_BLUE)
            self.res_x0 = 90
            canvas.create_rectangle(self.res_x0, 144, 300, 154, fill=Theme.HP_BG, outline="black")
            self.player_res_bar = canvas.create_rectangle(self.res_x0, 144, 300, 154,
                                                            fill=Theme.MANA_BLUE, outline="")
        elif isinstance(self.player, Warrior):
            canvas.create_text(60, 148, text="RAGE", anchor="w", font=Theme.FONT_SMALL, fill=Theme.RAGE_RED)
            self.res_x0 = 100
            canvas.create_rectangle(self.res_x0, 144, 300, 154, fill=Theme.HP_BG, outline="black")
            self.player_res_bar = canvas.create_rectangle(self.res_x0, 144, 300, 154,
                                                            fill=Theme.RAGE_RED, outline="")

        # ---- action buttons ----
        self.attack_btn = self.styled_button(canvas, 220, 590, "Attack", self.do_attack,
                                              width=180, height=50)
        self.special_btn = self.styled_button(canvas, 430, 590, self.special_label(), self.do_special,
                                               width=210, height=50, color=Theme.ACCENT_BLUE)
        self.styled_button(canvas, 660, 590, "Menu", self.confirm_quit,
                            width=140, height=50, color=Theme.TEXT_MUTED)

        # ---- battle log ----
        self.log_box = tk.Text(self.root, height=5, width=82, bg=Theme.PANEL, fg=Theme.TEXT_LIGHT,
                                font=Theme.FONT_LOG, relief="flat", insertbackground=Theme.TEXT_LIGHT,
                                state="disabled")
        self.log_box.place(x=58, y=440)

        self.update_ui(animate=False)

    # ---------------- UI refresh ----------------
    def update_ui(self, animate=True):
        canvas = self.canvas

        if animate:
            self._animate_bar_for(self.player_hp_bar, 60, 118, 240, self.player)
            self._animate_bar_for(self.enemy_hp_bar, 500, 118, 240, self.enemy)
        else:
            canvas.coords(self.player_hp_bar, 60, 118, 60 + 240 * self.player.health_ratio(), 138)
            canvas.coords(self.enemy_hp_bar, 500, 118, 500 + 240 * self.enemy.health_ratio(), 138)

        canvas.itemconfig(self.player_hp_text,
                           text=f"{self.player.get_health()}/{self.player.get_max_health()}")
        canvas.itemconfig(self.enemy_hp_text,
                           text=f"{self.enemy.get_health()}/{self.enemy.get_max_health()}")

        if self.player_res_bar is not None:
            if isinstance(self.player, Mage):
                ratio = self.player.mana / self.player.max_mana
            else:
                ratio = self.player.rage / self.player.max_rage
            full_w = 300 - self.res_x0
            canvas.coords(self.player_res_bar, self.res_x0, 144, self.res_x0 + full_w * ratio, 154)

        self.log_box.config(state="normal")
        self.log_box.delete(1.0, tk.END)
        for msg in self.battle.log[-6:]:
            self.log_box.insert(tk.END, msg + "\n")
        self.log_box.see(tk.END)
        self.log_box.config(state="disabled")

    def _animate_bar_for(self, bar_id, x0, y0, full_width, combatant):
        coords = self.canvas.coords(bar_id)
        current_w = coords[2] - coords[0]
        target_w = full_width * combatant.health_ratio()
        Effects.animate_bar(self.canvas, bar_id, x0, y0, target_w, current_w, height=20)

    def set_buttons_enabled(self, enabled):
        outline = Theme.ACCENT_GOLD if enabled else Theme.TEXT_MUTED
        outline2 = Theme.ACCENT_BLUE if enabled else Theme.TEXT_MUTED
        try:
            self.canvas.itemconfig(self.attack_btn[0], outline=outline)
            self.canvas.itemconfig(self.special_btn[0], outline=outline2)
        except tk.TclError:
            pass

    # ---------------- Player actions ----------------
    def do_attack(self):
        self._start_player_turn(special=False)

    def do_special(self):
        self._start_player_turn(special=True)

    def _start_player_turn(self, special):
        if self.busy or self.battle.is_over():
            return
        self.busy = True
        self.set_buttons_enabled(False)

        def on_impact():
            dmg = self.battle.player_attack(special=special)
            color = Theme.ACCENT_GOLD if special else Theme.HP_RED
            Effects.flash(self.canvas, self.enemy_sprite)
            Effects.shake(self.canvas, self.enemy_sprite)
            Effects.floating_text(self.canvas, self.enemy_sprite.x, self.enemy_sprite.y - 130,
                                   f"-{dmg}", color)
            self.update_ui()

        def after_player():
            if self.battle.is_over():
                self.end_battle()
            else:
                self.root.after(280, self._enemy_turn)

        Effects.lunge(self.canvas, self.player_sprite, LUNGE_DX * self.player_sprite.facing, 0,
                      on_impact=on_impact, on_done=after_player)

    # ---------------- Enemy turn ----------------
    def _enemy_turn(self):
        def on_impact():
            dmg, special = self.battle.enemy_attack()
            color = Theme.ACCENT_GOLD if special else Theme.HP_RED
            Effects.flash(self.canvas, self.player_sprite)
            Effects.shake(self.canvas, self.player_sprite)
            Effects.floating_text(self.canvas, self.player_sprite.x, self.player_sprite.y - 130,
                                   f"-{dmg}", color)
            self.update_ui()

        def after_enemy():
            self.busy = False
            if self.battle.is_over():
                self.end_battle()
            else:
                self.set_buttons_enabled(True)

        Effects.lunge(self.canvas, self.enemy_sprite, LUNGE_DX * self.enemy_sprite.facing, 0,
                      on_impact=on_impact, on_done=after_enemy)

    # ---------------- End of battle ----------------
    def end_battle(self):
        self.busy = True
        self.set_buttons_enabled(False)
        self.root.after(500, lambda: self.show_game_over(self.battle.get_winner()))

    def confirm_quit(self):
        if messagebox.askyesno("Quit Battle", "Leave this battle and return to the main menu?"):
            self.main_menu()

    # ==================================================================
    # GAME OVER
    # ==================================================================
    def show_game_over(self, winner):
        self.clear()
        canvas = self.new_canvas()

        if winner == "Player":
            self.draw_gradient(canvas, WIN_W, WIN_H, "#1d3a1d", Theme.BG_DARK)
            title, color = "VICTORY!", Theme.HP_GREEN
            sprite_cls = PLAYER_SPRITES[type(self.player).__name__]
            sprite = sprite_cls(400, 460, facing=1, scale=2.0)
            sub = f"{self.player.name} defeated the {self.enemy.name}!"
        else:
            self.draw_gradient(canvas, WIN_W, WIN_H, "#3a1d1d", Theme.BG_DARK)
            title, color = "DEFEAT...", Theme.HP_RED
            sprite_cls = ENEMY_SPRITES.get(type(self.enemy).__name__, GoblinSprite)
            sprite = sprite_cls(400, 460, facing=-1, scale=2.0)
            sub = f"The {self.enemy.name} was too strong this time."

        sprite.draw(canvas)
        canvas.create_text(400, 130, text=title, font=("Georgia", 38, "bold"), fill=color)
        canvas.create_text(400, 185, text=sub, font=Theme.FONT_BODY, fill=Theme.TEXT_MUTED)

        last_choice = type(self.player).__name__.lower()
        self.styled_button(canvas, 290, 580, "Play Again", lambda: self.start_game(last_choice),
                            width=180, height=50)
        self.styled_button(canvas, 510, 580, "Main Menu", self.main_menu,
                            width=180, height=50, color=Theme.TEXT_MUTED)
