"""
effects.py
----------
Small, reusable animation helpers built on Tk's canvas.after() scheduling.
Kept separate from gui.py so the *visuals* (how a hit looks) are decoupled
from the *rules* (how much damage a hit does) - the same separation of
concerns that battle.py vs characters.py/enemies.py demonstrates.

Every method here is a @staticmethod: Effects is just a namespace, not an
object with its own state - there is nothing to encapsulate, so a class
of static helpers is the right tool rather than free functions scattered
across gui.py.
"""


class Effects:

    @staticmethod
    def lunge(canvas, sprite, dx, dy, hold=80, step_delay=15, steps=6,
              on_impact=None, on_done=None):
        """Move a sprite forward, pause (impact moment), then return home."""
        start_x, start_y = sprite.x, sprite.y
        step_dx, step_dy = dx / steps, dy / steps

        def forward(i):
            if i >= steps:
                if on_impact:
                    on_impact()
                canvas.after(hold, lambda: backward(0))
                return
            sprite.move_to(canvas, sprite.x + step_dx, sprite.y + step_dy)
            canvas.after(step_delay, lambda: forward(i + 1))

        def backward(i):
            if i >= steps:
                sprite.move_to(canvas, start_x, start_y)
                if on_done:
                    on_done()
                return
            sprite.move_to(canvas, sprite.x - step_dx, sprite.y - step_dy)
            canvas.after(step_delay, lambda: backward(i + 1))

        forward(0)

    @staticmethod
    def shake(canvas, sprite, on_done=None, magnitude=8, step_delay=25):
        """Quick side-to-side jolt to sell a hit landing."""
        start_x = sprite.x
        offsets = [magnitude, -magnitude, magnitude * 0.6, -magnitude * 0.6, 0]

        def step(i):
            if i >= len(offsets):
                sprite.move_to(canvas, start_x, sprite.y)
                if on_done:
                    on_done()
                return
            sprite.move_to(canvas, start_x + offsets[i], sprite.y)
            canvas.after(step_delay, lambda: step(i + 1))

        step(0)

    @staticmethod
    def flash(canvas, sprite, color="#ff5555", duration=160):
        """Briefly recolor a sprite red, then restore its real colors."""
        sprite.set_color(canvas, color)
        canvas.after(duration, lambda: sprite.restore_colors(canvas))

    @staticmethod
    def floating_text(canvas, x, y, text, color, rise=44, steps=24, step_delay=20, font=None):
        """A damage/heal number that drifts upward and disappears."""
        item = canvas.create_text(x, y, text=text, fill=color,
                                   font=font or ("Verdana", 14, "bold"))
        step_rise = rise / steps

        def step(i):
            if i >= steps:
                canvas.delete(item)
                return
            canvas.move(item, 0, -step_rise)
            canvas.after(step_delay, lambda: step(i + 1))

        step(0)

    @staticmethod
    def animate_bar(canvas, bar_id, x0, y0, target_w, current_w, height=18,
                     steps=12, step_delay=15, on_done=None):
        """Smoothly resize a health/mana/rage bar rectangle to target_w."""
        target_w = max(0, target_w)
        diff = (target_w - current_w) / steps

        def step(i, w):
            if i >= steps:
                canvas.coords(bar_id, x0, y0, x0 + target_w, y0 + height)
                if on_done:
                    on_done()
                return
            w += diff
            canvas.coords(bar_id, x0, y0, x0 + w, y0 + height)
            canvas.after(step_delay, lambda: step(i + 1, w))

        step(0, current_w)
