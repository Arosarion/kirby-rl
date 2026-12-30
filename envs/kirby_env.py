import os
import stable_retro as retro
from gymnasium.wrappers import (
    GrayscaleObservation,
    ResizeObservation,
    FrameStackObservation,
)
from .reward import KirbyRewardCalculator
from .frame_skip import StochasticFrameSkip
from .discretizer import KirbyDiscretizer

ROOT = os.environ.get("KIRBY_INTEGRATIONS", "/Users/armandorosarion/Developer/kirby-rl/integrations")
GAME = "KirbyNightmareInDreamland-GBAdvance"
STATE = "Level1Start.state"

retro.data.add_custom_integration(ROOT)

def make_kirby(state=STATE, render_mode=None):
    """" Building one fully-wrapped kirby env"""
    retro.data.add_custom_integration(ROOT)
    env = retro.make(GAME, state=state, inttype=retro.data.Integrations.ALL,
                     render_mode=render_mode)
    env = KirbyDiscretizer(env)
    env = StochasticFrameSkip(env, n=4, stickprob=0.25)
    env = KirbyRewardCalculator(env)
    env = GrayscaleObservation(env, keep_dim=False)
    env = ResizeObservation(env, (84, 84))
    env = FrameStackObservation(env, 4)
    return env