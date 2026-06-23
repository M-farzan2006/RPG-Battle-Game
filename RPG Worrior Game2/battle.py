"""
battle.py
---------
Coordinates a single fight between any two Combatant objects. This class
never imports Warrior/Mage/Goblin/etc. - it only ever calls the abstract
Combatant interface (attack, special_attack, take_damage, is_alive).
That's the payoff of the abstraction in combatant.py: Battle is completely
decoupled from which concrete hero/monster it's running.
"""

import random


class Battle:
    def __init__(self, player, enemy):
        self.player = player
        self.enemy = enemy
        self.log = []
        self.turn = 1

    def player_attack(self, special=False):
        """Resolve one player action. Returns the damage dealt."""
        dmg = self.player.special_attack() if special else self.player.attack()
        self.enemy.take_damage(dmg)
        verb = "unleashes a SPECIAL move on" if special else "hits"
        self.log.append(f"{self.player.name} {verb} {self.enemy.name} for {dmg} damage")
        return dmg

    def enemy_attack(self):
        """Resolve one enemy action. Enemies occasionally use their special
        attack on their own. Returns (damage, was_special)."""
        special = random.random() < 0.25
        dmg = self.enemy.special_attack() if special else self.enemy.attack()
        self.player.take_damage(dmg)
        verb = "lands a fierce blow on" if special else "hits"
        self.log.append(f"{self.enemy.name} {verb} {self.player.name} for {dmg} damage")
        self.turn += 1
        return dmg, special

    def is_over(self):
        return not self.player.is_alive() or not self.enemy.is_alive()

    def get_winner(self):
        return "Player" if self.player.is_alive() else "Enemy"
