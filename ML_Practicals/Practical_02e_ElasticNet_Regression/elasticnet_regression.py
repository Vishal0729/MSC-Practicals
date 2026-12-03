import csv
from pathlib import Path
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

with Path(__file__).with_name('housing.csv').open(newline='') as file:
    data = list(csv.DictReader(file))
from sklearn.linear_model import ElasticNet

features = ['size', 'age', 'distance']
X = np.array([[float(row[key]) for key in features] for row in data])
y = np.array([float(row['price']) for row in data])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42)
model = ElasticNet(alpha=0.1, l1_ratio=0.5, max_iter=10000)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
print('Model: ElasticNet')
print('Features:', features)
print('Coefficients:', model.coef_.round(3))
print('Intercept:', round(model.intercept_, 3))
print('MSE:', round(mean_squared_error(y_test, predictions), 4))
print('R-squared:', round(r2_score(y_test, predictions), 4))
print('First prediction:', round(predictions[0], 3))
