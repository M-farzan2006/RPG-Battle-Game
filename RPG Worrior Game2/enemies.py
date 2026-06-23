"""
enemies.py
----------
Hostile creatures. Like characters.py, every monster inherits from
Combatant and overrides attack()/special_attack() - the same abstract
interface the heroes use, which is exactly why Battle can fight a
Character against an Enemy without special-casing either side.
"""

import random
from combatant import Combatant


class Enemy(Combatant):
    """Base class for all monsters. Basic attacks have random variance."""

    def attack(self):
        low = max(1, self.damage - 5)
        high = self.damage + 5
        return random.randint(low, high)

    def special_attack(self):
        return self.attack() + random.randint(5, 15)


class Goblin(Enemy):
    """Weak but quick - relies entirely on the base Enemy behaviour."""
    pass


class Orc(Enemy):
    """Bulkier brute - club smashes hit noticeably harder."""

    def special_attack(self):
        return self.attack() + random.randint(10, 20)


class Dragon(Enemy):
    """Boss-tier - breathes fire for big special damage."""

    def special_attack(self):
        return self.attack() + random.randint(15, 30)


# (class, display name, base HP, base damage)
ENEMY_TYPES = [
    (Goblin, "Goblin", 60, 10),
    (Orc, "Orc", 90, 15),
    (Dragon, "Dragon", 150, 25),
]


def create_enemy(level=1):
    """Factory function (OOP: simple Factory pattern) that builds a random
    monster of the correct concrete type, scaled by level."""
    cls, name, hp, dmg = random.choice(ENEMY_TYPES)
    return cls(name, hp + level * 10, dmg + level * 2)
