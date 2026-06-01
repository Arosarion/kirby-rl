import numpy as np
from pygba import GameWrapper, PyGBA
from memory.addresses import HP, LIVES, X_POS

# Action space
ACTIONS = [
    [],
    ['right'], # right movement
    ['left'], # left movement
    ['up'], # fly/open doors
    ['a'], # jump/fly
    ['b'], # suck/attack
    ['right', 'a'], # jump right
    ['right', 'b'], # attack right
    ['left', 'a'], # jump left
]


class KirbyNightmareLand(GameWrapper):
    def __init__(
            self,
            hp_loss_penalty: float = 1.0,
            death_penalty: float = 5.0,
            progress_reward: float = 0.1,
    ):
        self.hp_loss_penalty = hp_loss_penalty
        self.death_penalty = death_penalty
        self.progress_reward = progress_reward

        self._prev_hp = 48
        self._prev_lives = 2
        self._prev_x = 0
        self._max_x = 0
        self._prev_reward = 0.0

    def reward(self, gba: PyGBA, observation):
        # read current state from memory
        hp = gba.memory.read_u8(HP)
        lives = gba.memory.read_u8(LIVES)
        x = gba.memory.read_u16(X_POS)

        reward = 0.0

        # reward from moving right
        if x > self._max_x:
            reward += (x - self._max_x) * self.progress_reward
            self._max_x = x

        # penalty for taking damage
        if hp < self._prev_hp:
            reward -= (self._prev_hp - hp) * self.hp_loss_penalty

        # penalty for dying
        if lives < self._prev_lives:
            reward -= self.death_penalty

        self._prev_hp = hp
        self._prev_lives = lives
        self._prev_x = x

        return reward

    def reset(self, gba: PyGBA):
        self._prev_hp = 48
        self._prev_lives = 2
        self._prev_x = 0
        self._max_x = 0
        self._prev_reward = 0.0

    def is_done(self, gba: PyGBA):
        lives = gba.memory.read_u8(LIVES)
        return lives == 0

    def info(self, gba: PyGBA, observation):
        return {
            "hp": gba.memory.read_u8(HP),
            "lives": gba.memory.read_u8(LIVES),
            "x_pos": gba.memory.read_u16(X_POS),
            "max_x": self._max_x,
        }
