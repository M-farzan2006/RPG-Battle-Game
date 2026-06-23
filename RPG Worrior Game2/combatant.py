"""
combatant.py
------------
The root of the game's class hierarchy.

OOP CONCEPT: ABSTRACTION + INHERITANCE
Both playable Characters (characters.py) and hostile Enemies (enemies.py)
"are" combatants - they share health, damage taking, and an attack
interface. Pulling that shared behaviour up into one abstract class means
Battle (battle.py) can fight ANY two Combatants without knowing or caring
whether it's a Warrior, a Mage, a Goblin, or a Dragon. That's polymorphism:
the same battle.player_attack() / battle.enemy_attack() calls work no
matter which concrete subclass is plugged in.
"""

from abc import ABC, abstractmethod


class Combatant(ABC):
    """Anything that can fight in the arena: a hero or a monster."""

    def __init__(self, name, health, damage):
        self.name = name
        self._max_health = health
        self.__health = health      # OOP CONCEPT: ENCAPSULATION (name-mangled, private)
        self.damage = damage

    # ---------------- Encapsulated health access ----------------
    def get_health(self):
        """Read-only access to current health (no one can set it directly)."""
        return self.__health

    def get_max_health(self):
        return self._max_health

    def take_damage(self, dmg):
        """The ONLY way health can decrease - always clamped at 0."""
        self.__health = max(0, self.__health - dmg)

    def heal(self, amount):
        self.__health = min(self._max_health, self.__health + amount)

    def is_alive(self):
        return self.__health > 0

    def health_ratio(self):
        """Fraction (0.0 - 1.0) of health remaining, used to draw HP bars."""
        if self._max_health == 0:
            return 0
        return self.__health / self._max_health

    # ---------------- Behaviour every subclass MUST provide ----------------
    @abstractmethod
    def attack(self):
        """Return the damage dealt by a basic attack."""
        raise NotImplementedError

    @abstractmethod
    def special_attack(self):
        """Return the damage dealt by this combatant's signature move."""
        raise NotImplementedError

    def __repr__(self):
        return f"<{self.__class__.__name__} {self.name}: {self.get_health()}/{self._max_health} HP>"
