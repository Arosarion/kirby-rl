"""
build_integration.py - write the Kirby integration files and verify in two phases.

Addressing note (the thing that kept biting us):
  - get_ram() returns a FLAT array indexed from 0; HP sits at flat index 0x5588.
  - data.json uses ABSOLUTE addresses that map into the core's memory block,
    which is based at 0x02000000. So the data.json address = 0x02000000 + flat index.
    flat 0x5588 -> data.json 0x02005588, etc. Same byte, different coordinate system.

Phase 1 writes the variables with an EMPTY scenario (isolates address bugs).
Phase 2 restores the scenario (isolates scenario-format bugs).
"""
import os, json
import numpy as np
import stable_retro as retro

ROOT = "/Users/armandorosarion/Developer/kirby-rl/integrations"
GAME = "KirbyNightmareInDreamland-GBAdvance"
F    = os.path.join(ROOT, GAME)

# Full GBA bus addresses (block base 0x02000000 + the flat offsets we verified).
FULL = {"info": {
    "hp":    {"address": 0x02005588, "type": "|u1"},   # full health = 48
    "lives": {"address": 0x02007D48, "type": "|u1"},   # starts at 2 (one byte)
    "x":     {"address": 0x020055B8, "type": "<u2"},   # little-endian 2-byte
}}
SCENARIO = {
    "done":   {"variables": {"lives": {"op": "equal", "reference": 0}}},
    "reward": {"variables": {"x": {"reward": 1.0}}},
}

def write(data, scenario):
    json.dump(data,     open(os.path.join(F, "data.json"), "w"),     indent=2)
    json.dump(scenario, open(os.path.join(F, "scenario.json"), "w"), indent=2)

json.dump({"default_state": "Level1Start"},
          open(os.path.join(F, "metadata.json"), "w"), indent=2)

retro.data.add_custom_integration(ROOT)

RIGHT = 7  # mgba button index for RIGHT
def hold_right(env, n=60):
    rew, info = 0.0, {}
    for _ in range(n):
        a = np.zeros_like(env.action_space.sample()); a[RIGHT] = 1
        obs, rew, term, trunc, info = env.step(a)
    return info, rew

# ---------- Phase 1: variables only ----------
try:
    write(FULL, {})
    print("PHASE 1: full addresses, empty scenario")
    env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")
    obs, info = env.reset()
    print("  reset OK. info at start =", info)
    info2, _ = hold_right(env)
    print("  after RIGHT 60f. info =", info2)
    env.close()
except Exception as e:
    print("  PHASE 1 FAILED:", type(e).__name__, e)
    print("  --- dumping memory API so we can find the real block base ---")
    try:
        write({"info": {}}, {})
        env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")
        env.reset(); u = env.unwrapped
        for name in ("data", "em"):
            o = getattr(u, name, None)
            if o is not None:
                print("  ", name, "->", [a for a in dir(o) if not a.startswith("_")])
        env.close()
    except Exception as e2:
        print("  geometry dump also failed:", repr(e2))
    raise SystemExit(1)

# ---------- Phase 2: with scenario ----------
try:
    write(FULL, SCENARIO)
    print("PHASE 2: scenario restored (done: lives==0, reward: +dx)")
    env = retro.make(GAME, inttype=retro.data.Integrations.ALL, state="Level1Start")
    obs, info = env.reset()
    print("  reset OK. info at start =", info)
    info2, rew = hold_right(env)
    print("  after RIGHT 60f. info =", info2, " last reward =", rew)
    env.close()
    print("SUCCESS - integration complete")
except Exception as e:
    print("  PHASE 2 FAILED:", type(e).__name__, e)
    print("  (addresses are fine from Phase 1; this is a scenario.json format issue)")