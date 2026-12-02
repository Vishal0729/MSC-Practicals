"""
PRACTICAL 10(a)
Aim : Using advanced optimization techniques - EVOLUTIONARY (GENETIC) ALGORITHM -
      for hyperparameter tuning.

Model tuned : k-Nearest Neighbours pipeline on the Wine dataset (sklearn built-in,
              178 samples, 13 chemical features, 3 wine classes)
Genes (hyperparameters):
     scaler      : none / standard / minmax      (pre-processing choice)
     n_neighbors : 1 - 40
     weights     : uniform / distance
     p           : 1 (Manhattan) / 2 (Euclidean)
     leaf_size   : 10 - 60

Why KNN?  KNN is very sensitive to its hyperparameters (especially feature
scaling and k), so the effect of the optimisation is clearly visible:
the default KNN gets about 66% CV accuracy, the tuned one above 95%.

Genetic algorithm steps:
  1. Initial population of random individuals (hyperparameter sets)
  2. Fitness   = mean 5-fold stratified cross-validation accuracy
  3. Selection = tournament selection (best of 3 random individuals)
  4. Crossover = uniform crossover - each gene taken from either parent
  5. Mutation  = each gene changes with probability = mutation rate
  6. Elitism   = top individuals copied unchanged to the next generation

Improvements over the journal code:
  * real selection + crossover + mutation + elitism (journal only mutated copies)
  * fitness cache - identical individuals are never re-evaluated
  * plots the BEST and AVERAGE fitness per generation (journal plotted every
    single evaluation, which looks random and does not show convergence)
  * compares with the default model and checks the result on a held-out test set
  * fixed random seeds -> reproducible results

Install : pip install scikit-learn numpy matplotlib
Run     : python Practical_10a_Evolutionary_Algorithm_Tuning.py
          python Practical_10a_Evolutionary_Algorithm_Tuning.py --generations 20 --population 16
Output  : outputs/evolutionary_progress.png
"""
import os
import random
import argparse
import numpy as np

from sklearn.datasets import load_wine
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score, train_test_split, StratifiedKFold

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")

SPACE = {
    "scaler": ["none", "standard", "minmax"],
    "n_neighbors": list(range(1, 41)),
    "weights": ["uniform", "distance"],
    "p": [1, 2],
    "leaf_size": list(range(10, 61, 5)),
}
NUMERIC = {"n_neighbors", "leaf_size"}
DEFAULT = {"scaler": "none", "n_neighbors": 5, "weights": "uniform", "p": 2, "leaf_size": 30}


def build_model(ind):
    steps = []
    if ind["scaler"] == "standard":
        steps.append(("scaler", StandardScaler()))
    elif ind["scaler"] == "minmax":
        steps.append(("scaler", MinMaxScaler()))
    steps.append(("knn", KNeighborsClassifier(n_neighbors=ind["n_neighbors"], weights=ind["weights"],
                                              p=ind["p"], leaf_size=ind["leaf_size"])))
    return Pipeline(steps)


def random_individual():
    return {k: random.choice(v) for k, v in SPACE.items()}


def crossover(p1, p2):
    return {k: random.choice([p1[k], p2[k]]) for k in SPACE}


def mutate(ind, rate):
    child = dict(ind)
    for k, values in SPACE.items():
        if random.random() < rate:
            if k in NUMERIC:                                   # small step for numbers
                i = values.index(child[k]) + random.choice([-4, -3, -2, -1, 1, 2, 3, 4])
                child[k] = values[min(max(i, 0), len(values) - 1)]
            else:                                              # pick another category
                child[k] = random.choice([v for v in values if v != child[k]])
    return child


def tournament(scored, k=3):
    return max(random.sample(scored, k), key=lambda t: t[0])[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--population", type=int, default=12)
    parser.add_argument("--generations", type=int, default=15)
    parser.add_argument("--mutation_rate", type=float, default=0.25)
    parser.add_argument("--elite", type=int, default=2)
    args = parser.parse_args()

    random.seed(42); np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    X, y = load_wine(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    cache = {}

    def fitness(ind):
        key = tuple(ind[k] for k in SPACE)
        if key not in cache:
            cache[key] = cross_val_score(build_model(ind), X_train, y_train, cv=cv).mean()
        return cache[key]

    print(f"Dataset: Wine ({X.shape[0]} samples, {X.shape[1]} features, 3 classes)")
    print(f"GA: population={args.population}, generations={args.generations}, "
          f"mutation={args.mutation_rate}, elite={args.elite}")
    default_cv = fitness(DEFAULT)
    print(f"Default KNN {DEFAULT} -> CV accuracy {default_cv:.4f}\n")

    population = [random_individual() for _ in range(args.population)]
    best_per_gen, avg_per_gen, best_overall = [], [], (-1.0, None)

    for gen in range(1, args.generations + 1):
        scored = sorted(((fitness(ind), ind) for ind in population),
                        key=lambda t: t[0], reverse=True)
        best_per_gen.append(scored[0][0])
        avg_per_gen.append(float(np.mean([s for s, _ in scored])))
        if scored[0][0] > best_overall[0]:
            best_overall = scored[0]
        print(f"Generation {gen:2d} | best CV acc {scored[0][0]:.4f} | avg {avg_per_gen[-1]:.4f} | "
              f"best {scored[0][1]}")

        # next generation = elites + children (tournament -> crossover -> mutation)
        next_pop = [dict(ind) for _, ind in scored[:args.elite]]
        while len(next_pop) < args.population:
            next_pop.append(mutate(crossover(tournament(scored), tournament(scored)),
                                   args.mutation_rate))
        population = next_pop

    best_score, best_params = best_overall
    tuned = build_model(best_params).fit(X_train, y_train)
    default = build_model(DEFAULT).fit(X_train, y_train)

    print("\n================ RESULT ================")
    print(f"Best hyperparameters    : {best_params}")
    print(f"CV accuracy  (tuned)    : {best_score:.4f}")
    print(f"CV accuracy  (default)  : {default_cv:.4f}")
    print(f"Test accuracy (tuned)   : {tuned.score(X_test, y_test):.4f}")
    print(f"Test accuracy (default) : {default.score(X_test, y_test):.4f}")
    print(f"Unique models evaluated : {len(cache)}  "
          f"(full grid would need {np.prod([len(v) for v in SPACE.values()])})")

    gens = range(1, args.generations + 1)
    plt.figure(figsize=(8, 5))
    plt.plot(gens, best_per_gen, marker="o", label="Best in generation")
    plt.plot(gens, avg_per_gen, marker="s", label="Population average")
    plt.axhline(default_cv, color="red", linestyle="--", label="Default KNN")
    plt.xlabel("Generation"); plt.ylabel("5-fold CV accuracy")
    plt.title("Evolutionary Algorithm Optimization Progress")
    plt.grid(True); plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "evolutionary_progress.png")); plt.close()
    print(f"Plot saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
