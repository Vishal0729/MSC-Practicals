"""
PRACTICAL 2
Aim : Building a Natural Language Processing (NLP) model for sentiment analysis.

Pipeline:
  1. Text pre-processing  (lower-case, remove punctuation/numbers, stop-words,
                           lemmatisation using NLTK; negations like "not" are KEPT
                           because they flip sentiment)
  2. Feature extraction   (TF-IDF with unigrams + bigrams, e.g. "not good")
  3. Classifier           (Logistic Regression; compared with Multinomial Naive Bayes)
  4. Evaluation           (accuracy, classification report, confusion matrix,
                           5-fold cross-validation)
  5. Prediction on new sentences + most informative words

Install : pip install nltk scikit-learn numpy
Run     : python Practical_2_NLP_Sentiment_Analysis.py
          python Practical_2_NLP_Sentiment_Analysis.py --offline   (use bundled CSV)

Dataset : NLTK "movie_reviews" corpus (2,000 reviews) - downloaded automatically
          into  ./nltk_data  on first run. Without internet the program falls back
          to the bundled  data/sample_reviews.csv  (400 reviews).
"""
import os
import re
import csv
import argparse
import numpy as np
import nltk

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NLTK_DIR = os.path.join(BASE_DIR, "nltk_data")
OFFLINE_CSV = os.path.join(BASE_DIR, "data", "sample_reviews.csv")
nltk.data.path.insert(0, NLTK_DIR)

NEGATIONS = {"not", "no", "nor", "never", "don't", "isn't", "wasn't", "aren't",
             "didn't", "doesn't", "couldn't", "won't", "shouldn't", "wouldn't"}


def nltk_resource(name, path):
    """Download an NLTK resource into the local nltk_data folder if missing."""
    try:
        nltk.data.find(path)
        return True
    except LookupError:
        pass
    try:
        nltk.data.find(path.replace(".zip", ""))
        return True
    except LookupError:
        try:
            return nltk.download(name, download_dir=NLTK_DIR, quiet=True)
        except Exception:
            return False


def load_movie_reviews():
    if not nltk_resource("movie_reviews", "corpora/movie_reviews"):
        raise RuntimeError("movie_reviews corpus not available")
    from nltk.corpus import movie_reviews
    texts, labels = [], []
    for category in movie_reviews.categories():            # 'neg', 'pos'
        for fid in movie_reviews.fileids(category):
            texts.append(movie_reviews.raw(fid))
            labels.append(category)
    return texts, labels, "NLTK movie_reviews"


def load_offline_csv():
    texts, labels = [], []
    with open(OFFLINE_CSV, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["review"])
            labels.append("pos" if row["sentiment"] == "1" else "neg")
    return texts, labels, "bundled sample_reviews.csv"


class Preprocessor:
    """Cleans text with NLTK (stop-words + lemmatiser) - keeps negation words."""

    def __init__(self):
        if nltk_resource("stopwords", "corpora/stopwords"):
            from nltk.corpus import stopwords
            self.stop = set(stopwords.words("english")) - NEGATIONS
        else:                                               # tiny built-in fallback
            self.stop = {"a", "an", "the", "and", "or", "is", "was", "it", "this",
                         "that", "of", "to", "in", "for", "on", "with", "as", "i"}
        self.lemmatizer = None
        if nltk_resource("wordnet", "corpora/wordnet.zip"):
            try:
                from nltk.stem import WordNetLemmatizer
                WordNetLemmatizer().lemmatize("movies")      # test it works
                self.lemmatizer = WordNetLemmatizer()
            except Exception:
                self.lemmatizer = None
        if self.lemmatizer is None:
            from nltk.stem import PorterStemmer             # no download needed
            self.stemmer = PorterStemmer()

    def __call__(self, text):
        text = text.lower().replace("n't", " not")
        text = re.sub(r"[^a-z\s]", " ", text)                # drop punctuation/digits
        tokens = [t for t in text.split() if t not in self.stop and len(t) > 1]
        if self.lemmatizer:
            tokens = [self.lemmatizer.lemmatize(t) for t in tokens]
        else:
            tokens = [self.stemmer.stem(t) for t in tokens]
        return " ".join(tokens)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    if args.offline:
        texts, labels, source = load_offline_csv()
    else:
        try:
            texts, labels, source = load_movie_reviews()
        except Exception as err:
            print(f"Could not load NLTK movie_reviews ({err}); using bundled CSV.")
            texts, labels, source = load_offline_csv()
    print(f"Dataset : {source}  ({len(texts)} reviews, "
          f"{labels.count('pos')} pos / {labels.count('neg')} neg)")

    prep = Preprocessor()
    clean = [prep(t) for t in texts]
    print("\nExample after pre-processing:")
    print("  RAW  :", texts[0][:120].replace("\n", " "), "...")
    print("  CLEAN:", clean[0][:120], "...")

    X_train, X_test, y_train, y_test = train_test_split(
        clean, labels, test_size=0.2, random_state=42, stratify=labels)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=2000, C=5.0),
        "Multinomial Naive Bayes": MultinomialNB(),
    }
    best_name, best_model, best_acc = None, None, -1
    for name, clf in models.items():
        pipe = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                                      max_features=30000, sublinear_tf=True)),
            ("clf", clf),
        ])
        cv = cross_val_score(pipe, X_train, y_train, cv=5)
        pipe.fit(X_train, y_train)
        acc = accuracy_score(y_test, pipe.predict(X_test))
        print(f"\n{name}: 5-fold CV = {cv.mean():.4f} (+/- {cv.std():.4f}) | Test accuracy = {acc:.4f}")
        if acc > best_acc:
            best_name, best_model, best_acc = name, pipe, acc

    print(f"\n===== Best model: {best_name} =====")
    y_pred = best_model.predict(X_test)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("Classification Report:")
    print(classification_report(y_test, y_pred))
    print("Confusion Matrix [rows = true neg/pos, cols = predicted neg/pos]:")
    print(confusion_matrix(y_test, y_pred, labels=["neg", "pos"]))

    # Most informative features (only for the linear model)
    lr_pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2,
                                                  max_features=30000, sublinear_tf=True)),
                        ("clf", LogisticRegression(max_iter=2000, C=5.0))]).fit(X_train, y_train)
    vocab = np.array(lr_pipe.named_steps["tfidf"].get_feature_names_out())
    coef = lr_pipe.named_steps["clf"].coef_[0]                 # +ve => 'pos'
    print("Top positive words:", ", ".join(vocab[np.argsort(coef)[-10:][::-1]]))
    print("Top negative words:", ", ".join(vocab[np.argsort(coef)[:10]]))

    examples = [
        "I love this movie, it's amazing!",
        "I hate this movie, it's terrible.",
        "The story was not good and the acting was boring.",
        "Not bad at all, a surprisingly enjoyable film.",
    ]
    print("\nPredictions for Example Texts:")
    probs = best_model.predict_proba([prep(e) for e in examples])
    classes = list(best_model.classes_)
    for text, p in zip(examples, probs):
        label = classes[int(np.argmax(p))]
        print(f"  Text: {text:55s} -> {label.upper()} (confidence {p.max():.2f})")


if __name__ == "__main__":
    main()
