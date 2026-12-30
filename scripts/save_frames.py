"""
save_frames.py - render what the Level1Start state actually shows.

Saves PNGs at reset, through idle frames, and while holding RIGHT, so we can SEE
whether Kirby is in controllable gameplay and whether he moves. Output goes to
scripts/_x_shots/.
"""
import os
import numpy as np
import stable_retro as retro
from PIL import Image

ROOT = "/Users/armandorosarion/Developer/kirby-rl/integrations"
GAME = "KirbyNightmareInDreamland-GBAdvance"
OUT  = "/Users/armandorosarion/Developer/kirby-rl/scripts/_x_shots"
RIGHT = 7
os.makedirs(OUT, exist_ok=True)

retro.data.add_custom_integration(ROOT)
env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")
obs, info = env.reset()

def save(obs, name):
    Image.fromarray(np.asarray(obs, dtype=np.uint8)).save(os.path.join(OUT, name))

def step(btn=None):
    a = np.zeros_like(env.action_space.sample())
    if btn is not None:
        a[btn] = 1
    return env.step(a)

save(obs, "f000_reset.png")

# idle, saving every 30 frames up to 180
for i in range(1, 7):
    for _ in range(30):
        obs, *_rest = step(None)
    save(obs, f"idle_{i*30:03d}.png")
print("after idle, info =", _rest[-1])

# hold RIGHT, saving every 30 frames up to 180
info = {}
for i in range(1, 7):
    for _ in range(30):
        obs, rew, term, trunc, info = step(RIGHT)
    save(obs, f"right_{i*30:03d}.png")
    print(f"right {i*30:3d}: info = {info}")

env.close()
print("screenshots saved in", OUT)