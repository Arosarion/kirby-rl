import numpy as np
import gymnasium as gym

class StochasticFrameSkip(gym.Wrapper):
    """Reapeat each chosen action for 'n' frames, with a small chance each frame of sticking to the prev action.
    Frame-skip = fewer decision/second; sticky actions = robustness to exact timing.
    """
    def __init__(self, env, n=4, stickprob=0.25):
        super().__init__(env)
        self.n = n
        self.stickprob = stickprob
        self.curac = None
        self.rng = np.random.default_rng()

    def reset(self, **kwargs):
        self.curac = None
        return self.env.reset(**kwargs)

    def step(self, ac):
        total, term, trunc, info, obs = 0.0, False, False, {}, None
        for _ in range(self.n):
            if self.curac is None or self.rng.random() > self.stickprob:
                self.curac = ac
            obs, rew, term, trunc, info = self.env.step(self.curac)
            total += rew
            if term or trunc:
                break
        return obs, total, term, trunc, info