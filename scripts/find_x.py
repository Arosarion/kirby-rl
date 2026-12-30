"""
find_x.py - find Kirby's real horizontal-progress variable by behavior.

Snapshot RAM, hold RIGHT, snapshot again, and report which 16-bit little-endian
values INCREASED. The world-X / progress variable is the one that climbs as Kirby
walks right. Also reports how many bytes changed at all (if almost none, Kirby
isn't moving - a level-intro or state-timing problem, not an address problem).
"""
import numpy as np
import stable_retro as retro

ROOT = "/Users/armandorosarion/Developer/kirby-rl/integrations"
GAME = "KirbyNightmareInDreamland-GBAdvance"
RIGHT = 7

retro.data.add_custom_integration(ROOT)
env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")
env.reset()

def step(btn=None):
    a = np.zeros_like(env.action_space.sample())
    if btn is not None:
        a[btn] = 1
    return env.step(a)

def ram():
    return env.unwrapped.get_ram().astype(np.int32)

# clear any level-intro frames before measuring
for _ in range(90):
    step(None)

before = ram()
*_, info_b = step(None)
print("info before move:", info_b)

for _ in range(120):
    *_, info_a = step(RIGHT)
after = ram()
print("info after move :", info_a)

changed = np.nonzero(after - before)[0]
print("total bytes changed while holding RIGHT:", len(changed))
if len(changed) < 8:
    print("** very little changed -> Kirby likely isn't moving "
          "(level-intro / wrong button / state saved too early) **")

# the address we currently have
o = 0x55B8
b16 = int(before[o]) | (int(before[o + 1]) << 8)
a16 = int(after[o])  | (int(after[o + 1])  << 8)
print(f"current x candidate 0x020055B8: {b16} -> {a16}")

# behavioral hunt: 16-bit LE values that increased modestly (moving right)
cands = []
for o in range(len(before) - 1):
    b = int(before[o]) | (int(before[o + 1]) << 8)
    a = int(after[o])  | (int(after[o + 1])  << 8)
    d = a - b
    if 0 < d < 3000:
        cands.append((d, o, b, a))
cands.sort(reverse=True)
print("top u16-LE offsets that INCREASED (delta | flat | abs addr | before -> after):")
for d, o, b, a in cands[:25]:
    print(f"  +{d:5d} | 0x{o:05x} | 0x{0x02000000 + o:08x} | {b} -> {a}")

env.close()