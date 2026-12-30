import gymnasium as gym
class KirbyRewardCalculator(gym.Wrapper):

    def __init__(self, env, progress_scale=1.0, time_penalty=0.01,
                 death_penalty=5.0, stuck_limit=150):
        super().__init__(env)
        self.progress_scale = progress_scale
        self.time_penalty = time_penalty
        self.death_penalty = death_penalty
        self.stuck_limit = stuck_limit

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        self.max_x = info.get("x", 0) or 0
        self.start_lives = info.get("lives", 0) or 0
        self.stuck = 0
        return obs, info

    def step(self, action):
        obs, _r, term, trunc, info = self.env.step(action)
        x = info.get("x", self.max_x) or 0
        lives = info.get("lives", self.start_lives)

        reward = 0.0
        if x > self.max_x:
            reward += (x - self.max_x) * self.progress_scale
            self.max_x = x
            self.stuck = 0
        else:
            self.stuck += 1

        reward -= self.time_penalty

        if lives is not None and lives < self.start_lives:
            reward -= self.death_penalty
            term = True

        if self.stuck >= self.stuck_limit:
            trunc = True

        return obs, reward, term, trunc, info
