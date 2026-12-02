"""
PRACTICAL 1(b)
Aim : Implementing an advanced deep learning algorithm - Recurrent Neural
      Network (RNN / LSTM) - using TensorFlow / Keras.

Task: Classify movie reviews as Positive / Negative with a Bidirectional LSTM.

Install : pip install tensorflow numpy matplotlib
Run     : python Practical_1b_RNN_LSTM_Sentiment.py
          python Practical_1b_RNN_LSTM_Sentiment.py --epochs 2      (quick run)
          python Practical_1b_RNN_LSTM_Sentiment.py --offline       (use bundled CSV)

Dataset : IMDB movie reviews (25,000 train / 25,000 test) downloaded automatically
          by Keras on first run. If there is no internet (or --offline is used) the
          program uses the bundled file  data/sample_reviews.csv  (400 reviews).

Why not the 10-sentence list from the journal?  With only 10 sentences the test
set has 2 samples, so the reported accuracy is meaningless (it printed 0.0).
A real dataset is used here so the LSTM can actually learn.
"""
import os
import csv
import argparse
import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from tensorflow.keras import layers, models

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
OFFLINE_CSV = os.path.join(BASE_DIR, "data", "sample_reviews.csv")

VOCAB_SIZE = 10000
MAX_LEN = 200

NEW_REVIEWS = [
    "I love this movie, the acting was brilliant and the story was gripping.",
    "This movie is terrible, boring plot and awful acting. Total waste of time.",
    "A masterpiece in cinema, highly recommend it.",
    "Not worth watching, the ending was predictable and dull.",
]


# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
def load_imdb():
    """IMDB (already integer encoded) + an encoder for new raw sentences."""
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.imdb.load_data(num_words=VOCAB_SIZE)
    word_index = tf.keras.datasets.imdb.get_word_index()

    def encode(texts):
        seqs = []
        for t in texts:
            words = tf.keras.preprocessing.text.text_to_word_sequence(t)
            # Keras IMDB convention: 1 = start, 2 = OOV, real words are index + 3
            seq = [1] + [word_index[w] + 3 if w in word_index and word_index[w] + 3 < VOCAB_SIZE else 2
                         for w in words]
            seqs.append(seq)
        return tf.keras.utils.pad_sequences(seqs, maxlen=MAX_LEN)

    x_train = tf.keras.utils.pad_sequences(x_train, maxlen=MAX_LEN)
    x_test = tf.keras.utils.pad_sequences(x_test, maxlen=MAX_LEN)
    return (x_train, y_train), (x_test, y_test), encode, "IMDB (Keras)"


def load_offline_csv():
    """Bundled CSV -> TextVectorization layer builds the vocabulary."""
    texts, labels = [], []
    with open(OFFLINE_CSV, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["review"])
            labels.append(int(row["sentiment"]))
    texts, labels = np.array(texts), np.array(labels)
    rng = np.random.default_rng(42)
    idx = rng.permutation(len(texts))
    split = int(0.8 * len(texts))
    tr, te = idx[:split], idx[split:]

    vectorizer = layers.TextVectorization(max_tokens=VOCAB_SIZE,
                                          output_sequence_length=40)
    vectorizer.adapt(texts[tr])

    def encode(raw):
        return vectorizer(np.array(raw)).numpy()

    return ((encode(texts[tr]), labels[tr]), (encode(texts[te]), labels[te]),
            encode, "bundled sample_reviews.csv")


# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------
def build_lstm(seq_len):
    model = models.Sequential([
        layers.Input(shape=(seq_len,)),
        layers.Embedding(VOCAB_SIZE, 64, mask_zero=True),
        layers.Bidirectional(layers.LSTM(64)),
        layers.Dropout(0.4),
        layers.Dense(32, activation="relu"),
        layers.Dense(1, activation="sigmoid"),       # 1 = Positive, 0 = Negative
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--offline", action="store_true", help="use bundled CSV")
    args = parser.parse_args()

    tf.random.set_seed(42)
    np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    if args.offline:
        data = load_offline_csv()
    else:
        try:
            data = load_imdb()
        except Exception as err:
            print(f"IMDB download failed ({type(err).__name__}); using bundled CSV.")
            data = load_offline_csv()
    (x_train, y_train), (x_test, y_test), encode, source = data
    epochs = args.epochs if source.startswith("IMDB") else max(args.epochs, 10)
    print(f"Dataset: {source} | train {x_train.shape} | test {x_test.shape}")

    model = build_lstm(x_train.shape[1])
    model.summary()
    history = model.fit(x_train, y_train, validation_split=0.1,
                        epochs=epochs, batch_size=64, verbose=2)

    y_prob = model.predict(x_test, verbose=0).ravel()
    y_pred = (y_prob > 0.5).astype(int)
    acc = np.mean(y_pred == y_test)
    tp = np.sum((y_pred == 1) & (y_test == 1)); fp = np.sum((y_pred == 1) & (y_test == 0))
    fn = np.sum((y_pred == 0) & (y_test == 1))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    print(f"\nRNN (Bi-LSTM) Test Accuracy : {acc:.4f}")
    print(f"Precision : {precision:.4f}   Recall : {recall:.4f}")

    print("\nPredictions on new reviews:")
    probs = model.predict(encode(NEW_REVIEWS), verbose=0).ravel()
    for text, p in zip(NEW_REVIEWS, probs):
        label = "Positive" if p > 0.5 else "Negative"
        print(f"  [{label:8s} {p:.2f}] {text}")

    plt.figure(figsize=(6, 4))
    plt.plot(history.history["accuracy"], marker="o", label="train")
    plt.plot(history.history["val_accuracy"], marker="o", label="validation")
    plt.title("Bi-LSTM accuracy"); plt.xlabel("Epoch"); plt.legend(); plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "rnn_training_curve.png"))
    plt.close()
    print(f"\nTraining curve saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
