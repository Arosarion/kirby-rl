import os, gzip
import numpy as np
import stable_retro as retro
from PIL import Image
print(">>> building Level1Start state")

"""
The navigator
Discover the button sequence for the Kirby menus. Since this runs headless
you cant watch it live so the script saves screenshots at each step so 
you can see where you are and tune the sequence. 
"""
GAME = "KirbyNightmareInDreamland-GBAdvance"
CUSTOM_ROOT = "/Users/armandorosarion/Developer/kirby-rl/integrations"
game_dir = os.path.join(CUSTOM_ROOT, GAME)
SHOTS = os.path.join(CUSTOM_ROOT, "_nav_shots")
os.makedirs(SHOTS, exist_ok=True)

retro.data.add_custom_integration(CUSTOM_ROOT)
env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state=retro.State.NONE)
env.reset()

# GBA button order from the mgba core config:
# Buttons
BTN = {
    "B":0,
    "SELECT":2,
    "START":3,
    "UP":4,
    "DOWN":5,
    "LEFT":6,
    "RiGHT":7,
    "A":8,
    "L":10,
    "R":11
}
frame_count = 0
def hold(buttons, num_frames):
    """"
    Hold a set of button ([] = nothing) for N frames, save a screenshot at
    the end.
    """
    global frame_count
    action = np.zeros_like(env.action_space.sample())
    for b in buttons:
        action[BTN[b]] = 1
    obs = None
    for _ in range(num_frames):
        obs, *_ = env.step(action)
        frame_count += 1
    label = "+".join(buttons) if buttons else "idle"
    path = os.path.join(SHOTS, f"{frame_count:05d}_{label}.png")
    Image.fromarray(obs).save(path)
    print(f"saved {path}")
    return obs

hold([], 200)
hold(["START"], 5)
hold([], 90)
hold(["START"], 5)
hold([], 90)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 120)
hold(["A"], 5)
hold([], 200)
hold(["UP"], 5)
hold([], 120)

out = os.path.join(CUSTOM_ROOT, GAME, "Level1Start.state")
with gzip.open(out, "wb") as f:
    f.write(env.unwrapped.em.get_state())
env.close()
print(f">>> saved {out} ({os.path.getsize(out)} bytes)")
print(f">>> last screenshot: frame {frame_count:05d} in {SHOTS}")
