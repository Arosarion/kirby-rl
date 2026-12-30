"""
find_addresses.py - locate Kirby's HP / lives / X in the memory stable-retro exposes.

Why this exists:
  stable-retro reads a variable by an offset into the memory block the libretro
  mgba core exposes. The full GBA bus addresses we found in standalone mGBA
  (0x02xxxxxx) may fall OUTSIDE that block, which is what made reset() throw.
  This script loads the level with an empty data.json + scenario.json (so reset
  can't crash on an undefined / out-of-range variable), reads the raw RAM, and
  reports which offsets actually hold 48 (full HP) and 2 (lives). Those verified
  offsets are what we then write into data.json.
"""
import os, json, shutil
import numpy as np
import stable_retro as retro

ROOT   = "/Users/armandorosarion/Developer/kirby-rl/integrations"
GAME   = "KirbyNightmareInDreamland-GBAdvance"
folder = os.path.join(ROOT, GAME)

# Back up scenario.json once, then empty it so its done/reward references to
# `lives` and `x` don't crash reset() while those vars are undefined.
scn = os.path.join(folder, "scenario.json")
if not os.path.exists(scn + ".bak"):
    shutil.copy(scn, scn + ".bak")
json.dump({}, open(scn, "w"), indent=2)

# Make sure data.json is empty too (no variables -> update_ram has nothing to read).
json.dump({"info": {}}, open(os.path.join(folder, "data.json"), "w"), indent=2)

retro.data.add_custom_integration(ROOT)
env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")

obs, info = env.reset()
print("reset OK. info =", info)

# Step a few idle frames so RAM settles into the live level state.
for _ in range(10):
    obs, *_ = env.step(np.zeros_like(env.action_space.sample()))

ram = env.unwrapped.get_ram()
print("RAM size:", len(ram), " dtype:", ram.dtype)

def peek(o):
    return int(ram[o]) if 0 <= o < len(ram) else "OUT OF RANGE"

print("EWRAM-relative : 0x5588(hp)=", peek(0x5588),
      " 0x7D48(lives)=", peek(0x7D48),
      " 0x55B8(x)=", peek(0x55B8))
print("full-address   : 0x02005588=", peek(0x02005588),
      " 0x02007D48=", peek(0x02007D48))
print("offsets holding 48 (hp candidates):",
      [hex(i) for i in np.where(ram == 48)[0][:20]])
print("offsets holding 2 (lives candidates):",
      [hex(i) for i in np.where(ram == 2)[0][:20]])

env.close()