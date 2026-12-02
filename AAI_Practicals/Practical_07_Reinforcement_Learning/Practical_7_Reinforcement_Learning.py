"""
PRACTICAL 7
Aim : Applying reinforcement learning algorithms to solve complex
      decision-making problems.

Problem : A robot must find the safest, shortest route through a 6x6
          warehouse grid that contains walls (cannot enter) and pits
          (large penalty, episode ends) to reach the goal.
Algorithm : Tabular Q-learning with an epsilon-greedy policy and epsilon decay.

        Q(s,a) <- Q(s,a) + alpha * [ r + gamma * max_a' Q(s',a') - Q(s,a) ]
        (for terminal states the future term is 0)

Improvements over the journal code:
  * harder, more "complex" environment (walls + pits) instead of an empty grid
  * terminal states handled correctly (no bootstrapping from the goal / pit)
  * epsilon decays from exploration to exploitation
  * learned policy is tested: greedy path from start to goal is printed
  * plot orientation fixed (journal's invert_yaxis() drew the grid upside down)
  * walls/pits/goal show no arrow, plots are saved (work without a display)

Install : pip install numpy matplotlib
Run     : python Practical_7_Reinforcement_Learning.py
          python Practical_7_Reinforcement_Learning.py --episodes 3000
Outputs : outputs/rl_learned_policy.png, outputs/rl_training_rewards.png
"""
import os
import argparse
import random
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")

# ---------------------------------------------------------------- environment
GRID = [
    "S..#..",
    ".#.#.#",
    ".#....",
    ".P##P.",
    "....#.",
    "##P..G",
]
ROWS, COLS = len(GRID), len(GRID[0])
ACTIONS = ["up", "down", "left", "right"]
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
ARROWS = {"up": "\u2191", "down": "\u2193", "left": "\u2190", "right": "\u2192"}

START = next((r, c) for r in range(ROWS) for c in range(COLS) if GRID[r][c] == "S")
GOAL = next((r, c) for r in range(ROWS) for c in range(COLS) if GRID[r][c] == "G")

R_STEP, R_WALL, R_PIT, R_GOAL = -1, -5, -100, 100


def step(state, action):
    """Returns next_state, reward, done."""
    dr, dc = MOVES[action]
    r, c = state[0] + dr, state[1] + dc
    if not (0 <= r < ROWS and 0 <= c < COLS) or GRID[r][c] == "#":
        return state, R_WALL, False                      # bumped into wall/edge
    if GRID[r][c] == "P":
        return (r, c), R_PIT, True
    if (r, c) == GOAL:
        return (r, c), R_GOAL, True
    return (r, c), R_STEP, False


# ---------------------------------------------------------------- agent
def choose_action(q, state, epsilon):
    if random.random() < epsilon:
        return random.randrange(len(ACTIONS))                 # explore
    values = q[state]
    best = np.flatnonzero(values == values.max())
    return int(random.choice(best))                           # exploit (random tie-break)


def train(episodes, alpha, gamma, eps_start, eps_end, max_steps):
    q = np.zeros((ROWS, COLS, len(ACTIONS)))
    rewards, successes = [], 0
    for ep in range(episodes):
        epsilon = max(eps_end, eps_start * (1 - ep / (0.8 * episodes)))   # linear decay
        state, total = START, 0
        for _ in range(max_steps):
            a = choose_action(q, state, epsilon)
            nxt, reward, done = step(state, ACTIONS[a])
            target = reward if done else reward + gamma * np.max(q[nxt])
            q[state][a] += alpha * (target - q[state][a])
            state, total = nxt, total + reward
            if done:
                successes += state == GOAL
                break
        rewards.append(total)
        if (ep + 1) % (episodes // 10) == 0:
            print(f"Episode {ep + 1:5d} | epsilon {epsilon:.3f} | "
                  f"avg reward (last {episodes // 10}) {np.mean(rewards[-(episodes // 10):]):8.2f}")
    print(f"Goal reached in {successes}/{episodes} training episodes")
    return q, rewards


def greedy_path(q, max_steps=50):
    state, path, total = START, [START], 0
    for _ in range(max_steps):
        nxt, reward, done = step(state, ACTIONS[int(np.argmax(q[state]))])
        total += reward
        path.append(nxt)
        state = nxt
        if done:
            break
    return path, total, state == GOAL


# ---------------------------------------------------------------- plots
def plot_policy(q, path, filename):
    colour = {".": [1, 1, 1], "S": [0.8, 0.9, 1], "#": [0.25, 0.25, 0.25],
              "P": [1, 0.6, 0.6], "G": [0.6, 1, 0.6]}
    img = np.array([[colour[GRID[r][c]] for c in range(COLS)] for r in range(ROWS)])
    on_path = set(path)
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(img)                     # row 0 at the top - same as the GRID text
    for r in range(ROWS):
        for c in range(COLS):
            cell = GRID[r][c]
            if cell in "#PG":
                ax.text(c, r, {"#": "WALL", "P": "PIT", "G": "GOAL"}[cell],
                        ha="center", va="center", fontsize=9, weight="bold")
                continue
            best = ACTIONS[int(np.argmax(q[r, c]))]
            ax.text(c, r, ARROWS[best], ha="center", va="center", fontsize=20,
                    color="blue" if (r, c) in on_path else "black")
    ax.set_xticks(range(COLS)); ax.set_yticks(range(ROWS))
    ax.set_xticks(np.arange(-0.5, COLS), minor=True); ax.set_yticks(np.arange(-0.5, ROWS), minor=True)
    ax.grid(which="minor", color="grey", linewidth=1)
    ax.grid(which="major", visible=False)
    ax.set_title("Learned policy (Q-learning)  - blue = greedy path")
    plt.tight_layout(); plt.savefig(filename); plt.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--alpha", type=float, default=0.1)
    parser.add_argument("--gamma", type=float, default=0.95)
    args = parser.parse_args()

    random.seed(42); np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    print("Environment (S=start, G=goal, #=wall, P=pit):")
    print("\n".join("   " + " ".join(row) for row in GRID))
    print()

    q, rewards = train(args.episodes, args.alpha, args.gamma,
                       eps_start=1.0, eps_end=0.05, max_steps=200)

    path, total, reached = greedy_path(q)
    print("\nGreedy path after training:")
    print("   " + " -> ".join(f"({r},{c})" for r, c in path))
    print(f"Steps: {len(path) - 1} | Total reward: {total} | Goal reached: {reached}")

    print("\nLearned policy:")
    for r in range(ROWS):
        print("   " + " ".join(GRID[r][c] if GRID[r][c] in "#PG"
                               else ARROWS[ACTIONS[int(np.argmax(q[r, c]))]] for c in range(COLS)))

    plot_policy(q, path, os.path.join(OUT_DIR, "rl_learned_policy.png"))
    window = 50
    smooth = np.convolve(rewards, np.ones(window) / window, mode="valid")
    plt.figure(figsize=(7, 4))
    plt.plot(rewards, alpha=0.3, label="episode reward")
    plt.plot(range(window - 1, len(rewards)), smooth, label=f"{window}-episode average")
    plt.xlabel("Episode"); plt.ylabel("Total reward"); plt.title("Q-learning training progress")
    plt.legend(); plt.grid(True); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "rl_training_rewards.png")); plt.close()
    print(f"\nPlots saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
