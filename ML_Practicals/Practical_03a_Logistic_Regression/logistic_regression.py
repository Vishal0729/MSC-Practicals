import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_curve, roc_auc_score

X, y = make_classification(n_samples=600, n_features=8,
                           n_informative=5, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(X_train, y_train)
pred = model.predict(X_test)
prob = model.predict_proba(X_test)[:, 1]
print('Accuracy:', round(accuracy_score(y_test, pred), 3))
print('Precision:', round(precision_score(y_test, pred), 3))
print('Recall:', round(recall_score(y_test, pred), 3))
print('ROC AUC:', round(roc_auc_score(y_test, prob), 3))
fpr, tpr, _ = roc_curve(y_test, prob)
plt.plot(fpr, tpr, label='Logistic regression')
plt.plot([0, 1], [0, 1], '--', label='Random baseline')
plt.xlabel('False positive rate')
plt.ylabel('True positive rate')
plt.title('ROC curve')
plt.legend()
output = Path(__file__).with_name('roc_curve.png')
plt.savefig(output, dpi=120, bbox_inches='tight')
print('ROC chart saved:', output.name)
