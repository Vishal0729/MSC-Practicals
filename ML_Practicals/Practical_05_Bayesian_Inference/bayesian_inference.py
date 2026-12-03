# Bayes theorem with Laplace smoothing for a categorical weather example.
import csv
from pathlib import Path

with Path(__file__).with_name('weather.csv').open(newline='') as file:
    rows = list(csv.DictReader(file))
classes = sorted({row['Play'] for row in rows})
features = ['Outlook', 'Wind']
sample = {'Outlook': 'Sunny', 'Wind': 'Weak'}
scores = {}
for label in classes:
    subset = [row for row in rows if row['Play'] == label]
    probability = len(subset) / len(rows)
    for feature in features:
        values = {row[feature] for row in rows}
        matches = sum(row[feature] == sample[feature] for row in subset)
        probability *= (matches + 1) / (len(subset) + len(values))
    scores[label] = probability
normalizer = sum(scores.values())
posterior = {label: score / normalizer for label, score in scores.items()}
print('Evidence:', sample)
print('Posterior probabilities:', {k: round(v, 3) for k, v in posterior.items()})
print('Bayesian prediction:', max(posterior, key=posterior.get))
