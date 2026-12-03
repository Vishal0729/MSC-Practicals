import csv
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score

with Path(__file__).with_name('iris.csv').open(newline='') as file:
    rows = list(csv.DictReader(file))
features = ['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
X = np.array([[float(row[key]) for key in features] for row in rows])
y = np.array([int(row['species']) for row in rows])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
model = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))
model.fit(X_train, y_train)
pred = model.predict(X_test)
for index, (actual, predicted) in enumerate(zip(y_test, pred), start=1):
    result = 'Correct' if actual == predicted else 'Wrong'
    print(f'Sample {index:02}: {result} (actual={actual}, predicted={predicted})')
print('Accuracy:', round(accuracy_score(y_test, pred), 3))
