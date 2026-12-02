"""
PRACTICAL 10(b)
Aim : Using advanced optimization techniques - BAYESIAN OPTIMIZATION - for
      hyperparameter tuning.

Model tuned : Support Vector Machine (RBF kernel) on the Digits dataset
              (sklearn built-in, 1,797 8x8 images, 10 classes)
Hyperparams : C      in [1e-2, 1e3]   (log scale)
              gamma  in [1e-5, 1e0]   (log scale)

How Bayesian optimization works (implemented from scratch here):
  1. evaluate a few random points (initial design)
  2. fit a GAUSSIAN PROCESS surrogate model:  accuracy ~ GP(log C, log gamma)
  3. use the EXPECTED IMPROVEMENT acquisition function to pick the next point
     (balances exploitation = high predicted mean and exploration = high uncertainty)
  4. evaluate it with cross-validation, add to data, repeat

NOTE: the journal's "Bayesian optimization" code was actually RANDOM SEARCH
(random.randint for every trial, no surrogate model). Here random search is kept
only as a BASELINE, and both methods get the same evaluation budget so they can
be compared fairly.

Install : pip install scikit-learn scipy numpy matplotlib
Run     : python Practical_10b_Bayesian_Optimization_Tuning.py
          python Practical_10b_Bayesian_Optimization_Tuning.py --budget 30
Outputs : outputs/bayesian_vs_random.png, outputs/bayesian_search_space.png
"""
import os
import argparse
import warnings
import numpy as np
from scipy.stats import norm

from sklearn.datasets import load_digits
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, train_test_split, StratifiedKFold
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, ConstantKernel, WhiteKernel

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")

# search space in log10 units
BOUNDS = np.array([[-2.0, 3.0],     # log10(C)
                   [-5.0, 0.0]])    # log10(gamma)


def to_params(x):
    return {"C": 10 ** x[0], "gamma": 10 ** x[1]}


def expected_improvement(mu, sigma, best, xi=0.01):
    sigma = np.maximum(sigma, 1e-9)
    z = (mu - best - xi) / sigma
    return (mu - best - xi) * norm.cdf(z) + sigma * norm.pdf(z)


def sample_points(rng, n):
    return rng.uniform(BOUNDS[:, 0], BOUNDS[:, 1], size=(n, 2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--budget", type=int, default=25, help="total evaluations")
    parser.add_argument("--n_init", type=int, default=5, help="random initial points")
    args = parser.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)

    X, y = load_digits(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    def objective(x):
        model = make_pipeline(StandardScaler(), SVC(kernel="rbf", **to_params(x)))
        return cross_val_score(model, X_train, y_train, cv=cv).mean()

    print(f"Dataset: Digits ({X.shape[0]} samples, {X.shape[1]} features, 10 classes)")
    print(f"Budget: {args.budget} evaluations ({args.n_init} random + "
          f"{args.budget - args.n_init} Bayesian)\n")

    # ------------------------------------------------ Bayesian optimization
    rng = np.random.default_rng(42)
    X_obs = sample_points(rng, args.n_init)
    y_obs = np.array([objective(x) for x in X_obs])
    for i, (x, s) in enumerate(zip(X_obs, y_obs), 1):
        p = to_params(x)
        print(f"[BO  init {i:2d}] C={p['C']:10.4f}  gamma={p['gamma']:.6f}  acc={s:.4f}")

    kernel = ConstantKernel(1.0) * Matern(length_scale=[1.0, 1.0], nu=2.5) + WhiteKernel(1e-4)
    for it in range(args.n_init + 1, args.budget + 1):
        gp = GaussianProcessRegressor(kernel=kernel, normalize_y=True,
                                      n_restarts_optimizer=3, random_state=42)
        gp.fit(X_obs, y_obs)
        candidates = sample_points(rng, 3000)
        mu, sigma = gp.predict(candidates, return_std=True)
        ei = expected_improvement(mu, sigma, y_obs.max())
        x_next = candidates[np.argmax(ei)]
        s = objective(x_next)
        X_obs = np.vstack([X_obs, x_next]); y_obs = np.append(y_obs, s)
        p = to_params(x_next)
        print(f"[BO  iter {it:2d}] C={p['C']:10.4f}  gamma={p['gamma']:.6f}  acc={s:.4f}  "
              f"(EI={ei.max():.5f}, best so far {y_obs.max():.4f})")

    # ------------------------------------------------ Random search baseline
    print("\nRandom search baseline (same budget):")
    rng_rs = np.random.default_rng(7)
    X_rs = sample_points(rng_rs, args.budget)
    y_rs = np.array([objective(x) for x in X_rs])
    print(f"Random search best CV accuracy: {y_rs.max():.4f}")

    # ------------------------------------------------ results
    best_x = X_obs[np.argmax(y_obs)]
    best_params = to_params(best_x)
    final = make_pipeline(StandardScaler(), SVC(kernel="rbf", **best_params)).fit(X_train, y_train)
    default = make_pipeline(StandardScaler(), SVC(kernel="rbf")).fit(X_train, y_train)

    print("\n================ RESULT ================")
    print(f"Best hyperparameters (Bayesian): C = {best_params['C']:.4f}, "
          f"gamma = {best_params['gamma']:.6f}")
    print(f"Best CV accuracy   Bayesian : {y_obs.max():.4f}   | Random search : {y_rs.max():.4f}")
    print(f"Best found at evaluation -> Bayesian: #{int(np.argmax(y_obs)) + 1}, "
          f"Random search: #{int(np.argmax(y_rs)) + 1}")
    print(f"Poor trials (acc < 0.90) -> Bayesian: {int(np.sum(y_obs < 0.90))}, "
          f"Random search: {int(np.sum(y_rs < 0.90))}")
    print(f"Test accuracy (Bayesian-tuned SVM): {final.score(X_test, y_test):.4f}")
    print(f"Test accuracy (default SVM)       : {default.score(X_test, y_test):.4f}")

    # Plot 1: best-so-far comparison
    t = np.arange(1, args.budget + 1)
    plt.figure(figsize=(8, 5))
    plt.plot(t, np.maximum.accumulate(y_obs), marker="o", label="Bayesian optimization (GP + EI)")
    plt.plot(t, np.maximum.accumulate(y_rs), marker="s", label="Random search")
    plt.scatter(t, y_obs, s=12, alpha=0.4, color="C0")
    plt.scatter(t, y_rs, s=12, alpha=0.4, color="C1")
    plt.axvline(args.n_init + 0.5, color="grey", linestyle="--", label="end of random initial design")
    plt.xlabel("Evaluation"); plt.ylabel("CV accuracy (best so far)")
    plt.title("Bayesian Optimization vs Random Search")
    plt.ylim(max(0.0, min(y_obs.min(), y_rs.min()) - 0.02), 1.0)
    plt.grid(True); plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "bayesian_vs_random.png")); plt.close()

    # Plot 2: GP surrogate surface with sampled points
    gp = GaussianProcessRegressor(kernel=kernel, normalize_y=True, random_state=42).fit(X_obs, y_obs)
    gc, gg = np.meshgrid(np.linspace(*BOUNDS[0], 80), np.linspace(*BOUNDS[1], 80))
    surface = np.clip(gp.predict(np.c_[gc.ravel(), gg.ravel()]).reshape(gc.shape), 0, 1)
    plt.figure(figsize=(7, 5.5))
    cs = plt.contourf(gc, gg, surface, levels=30, cmap="viridis")
    plt.colorbar(cs, label="GP predicted CV accuracy")
    plt.scatter(X_obs[:args.n_init, 0], X_obs[:args.n_init, 1], c="white", edgecolor="k",
                label="initial random points")
    plt.scatter(X_obs[args.n_init:, 0], X_obs[args.n_init:, 1], c="orange", edgecolor="k",
                label="points chosen by EI")
    plt.scatter(*best_x, marker="*", s=300, c="red", edgecolor="k", label="best")
    plt.xlabel("log10(C)"); plt.ylabel("log10(gamma)")
    plt.title("Gaussian-process surrogate of the search space")
    plt.legend(loc="lower left", fontsize=8); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "bayesian_search_space.png")); plt.close()
    print(f"Plots saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
