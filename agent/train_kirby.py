"""
    Train PPO agent on Kirby level1
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import SubprocVecEnv, VecMonitor
from stable_baselines3.common.callbacks import CheckpointCallback

from envs.kirby_env import make_kirby

# knobs
NUM_ENVS = 8
TOTAL_TIMESTEPS = 2_000_000
CKPT_DIR = "checkpoints"

def env_fn():
   """
   each SubprocVecEnv worker is its own process one emulator per process 
   which is exactly stable-retro requires
   """""
   return make_kirby()

def main():
    os.makedirs(CKPT_DIR, exist_ok=True)
    venv = SubprocVecEnv([env_fn for _ in range(NUM_ENVS)])
    venv = VecMonitor(venv)

    model= PPO(
        policy= "CnnPolicy", # NatureCNN over the 4x84x84 frame stack
        env=venv,
        learning_rate=2.5e-4,
        n_steps=128, # steps per env per update 128*8 = 1024 rollout
        batch_size=256,
        n_epochs=4,
        gamma=0.99, # discount: values future progress
        gae_lambda=0.95,
        clip_range=0.1,
        ent_coef=0.01,
        vf_coef=0.5,
        max_grad_norm=0.5,
        verbose=1,
        tensorboard_log="tb_logs",
    )

    # save a checkpoint roughly every 100k total timesteps
    ckpt = CheckpointCallback(
        save_freq=max(100_000 // NUM_ENVS, 1),
        save_path=CKPT_DIR,
        name_prefix="kirby_ppo",
    )

    model.learn(total_timesteps=TOTAL_TIMESTEPS, callback=ckpt)
    model.save(os.path.join(CKPT_DIR, "kirby_ppo_final"))
    venv.close()

if __name__ == "__main__":
    main()


















