from pygba import PyGBA, PyGBAEnv
from envs.kirby_env import KirbyNightmareLand, ACTIONS

ROM_PATH = "/Users/armandorosarion/Developer/kirby-rl/roms/Kirby - Nightmare in Dreamland (U) [!].gba"


def main():
    # load the ROM and create the env
    gba = PyGBA.load(ROM_PATH)
    game_wrapper = KirbyNightmareLand()
    env = PyGBAEnv(gba, game_wrapper)

    # run a random agent for 1 episode
    obs, info = env.reset()
    total_reward = 0
    steps = 0

    print("Starting random agent...")

    while True:
        # pick a random action
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)

        total_reward += reward
        steps += 1

        if steps % 100 == 0:
            print(
                f"Steps: {steps} | Reward: {total_reward:.3f} "
                f"| HP: {info['hp']} | Lives: {info['lives']} "
                f"| X: {info['x_pos']}")

        if terminated or truncated:
            print(f"Episode ended! Steps: {steps} |"
                  f"Total reward: {total_reward:.3f}")
            break

if __name__ == "__main__":
    main()
