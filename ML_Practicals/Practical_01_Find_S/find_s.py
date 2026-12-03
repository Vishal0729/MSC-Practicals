import csv
from pathlib import Path

path = Path(__file__).with_name('enjoysport.csv')
with path.open(newline='') as file:
    rows = list(csv.DictReader(file))
features = ['Sky', 'AirTemp', 'Humidity', 'Wind', 'Water', 'Forecast']
positive = [row for row in rows if row['EnjoySport'].strip().lower() == 'yes']
if not positive:
    raise ValueError('At least one positive example is required')
hypothesis = [positive[0][feature] for feature in features]
for row in positive[1:]:
    hypothesis = [value if value == row[key] else '?'
                  for key, value in zip(features, hypothesis)]
print('Positive examples:', len(positive))
print('Features:', features)
print('Final FIND-S hypothesis:', hypothesis)
assert hypothesis == ['Sunny', 'Warm', '?', 'Strong', '?', '?']
