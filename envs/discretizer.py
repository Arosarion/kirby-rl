import numpy as np
import gymnasium as gym

""" Collapse 12 buttons action space into 9 action combination. 
"""
class KirbyDiscretizer(gym.ActionWrapper):
    # Action space
    COMBOS = [
        [],  # 0 no-op
        ["RIGHT"],  # 1 R movement
        ["LEFT"],  # 2 L movement
        ["RIGHT","A"], #3 jump R
        ["LEFT", "A"], #4 jump L
        ["A"],  # 5 jump/fly
        ["B"],  # 6 suck/attack
        ["DOWN"],  # 7 duck/swallow
        ["UP"],  # 8 fly/open doors
    ]

    def __init__(self, env):
        super().__init__(env)
        buttons = getattr(env.unwrapped, "buttons")
        self._actions = []
        for combo in self.COMBOS:
            arr = np.zeros(len(buttons), dtype=np.uint8)
            for b in combo:
                arr[buttons.index(b)] = 1
            self._actions.append(arr)  # (1) out to the `for combo` level
        self.action_space = gym.spaces.Discrete(len(self._actions))  # (2) out of the loop entirely

    def action(self, act):  # (3) out to CLASS level, not inside __init__
        return self._actions[act].copy()