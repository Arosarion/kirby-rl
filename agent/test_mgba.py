import stable_retro
import stable_baselines3
import torch

print("stable_baseline3: ", stable_baselines3.__version__)
print("torch: ", torch.__version__ ,"| CUDA available: ", torch.cuda.is_available())
print("games known to stable_retro: ", len(stable_retro.data.list_games()))

import os
cores_dir = os.path.join(os.path.dirname(stable_retro.__file__), "cores")
print("\nCores on disk:")
for f in sorted(os.listdir(cores_dir)):
    print(" ", f)