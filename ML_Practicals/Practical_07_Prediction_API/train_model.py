from pathlib import Path
import pickle
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

iris = load_iris()
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(iris.data, iris.target)
path = Path(__file__).with_name('iris_model.pkl')
with path.open('wb') as file:
    pickle.dump(model, file)
print('Saved trained Iris classification model:', path.name)
