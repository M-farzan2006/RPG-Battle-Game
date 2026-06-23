"""
characters.py
-------------
Playable heroes. Every class inherits from Combatant and overrides
attack()/special_attack() differently - classic OOP POLYMORPHISM:
the GUI calls player.attack() without ever checking "if warrior... elif
mage..."; each subclass just knows how to do its own thing.
"""

from combatant import Combatant


class Character(Combatant):
    """Common base for all player-controlled heroes."""

    def __init__(self, name, health, damage):
        super().__init__(name, health, damage)
        self.level = 1


class Warrior(Character):
    """Tough melee fighter. Builds RAGE on every swing; Power Strike spends it."""

    def __init__(self, name, health, damage):
        super().__init__(name, health, damage)
        self.rage = 0          # extra encapsulated state unique to Warrior
        self.max_rage = 100

    def attack(self):
        self.rage = min(self.max_rage, self.rage + 15)
        return self.damage + 10

    def special_attack(self):
        """Power Strike: damage scales with banked rage, then resets it."""
        bonus = self.rage
        self.rage = 0
        return self.damage + 20 + bonus // 5


class Mage(Character):
    """Glass-cannon spellcaster. Fireball costs mana; runs out and you're
    stuck auto-attacking until mana regenerates."""

    def __init__(self, name, health, damage):
        super().__init__(name, health, damage)
        self.max_mana = 100
        self.mana = self.max_mana

    def attack(self):
        self.mana = min(self.max_mana, self.mana + 10)
        return self.damage + 15

    def special_attack(self):
        """Fireball: costs 40 mana. Falls back to a normal hit if you can't pay."""
        if self.mana < 40:
            return self.attack()
        self.mana -= 40
        return self.damage + 35

    def has_mana_for_special(self):
        return self.mana >= 40


class Archer(Character):
    """Swift ranger. No resource to manage - reliable, lower ceiling."""

    def attack(self):
        return self.damage + 8

    def special_attack(self):
        """Double Shot: two arrows in quick succession."""
        return (self.damage + 5) * 2
