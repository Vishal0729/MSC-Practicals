"""
PRACTICAL 4
Aim : Developing a recommendation system using collaborative filtering /
      deep learning approaches.

Model : Neural Collaborative Filtering (NeuMF) in TensorFlow/Keras
        = GMF branch (user-emb * item-emb, i.e. matrix factorisation)
        + MLP branch (concat(user-emb, item-emb) -> Dense layers)
        + user / item bias terms
        Output is a predicted rating (1-5).

Improvements over the journal code:
  * real dataset with a proper train / test split (journal trained and
    "evaluated" on the same 10 ratings)
  * evaluation with RMSE / MAE compared against a simple baseline
  * recommendations EXCLUDE movies the user has already rated
    (journal recommended items the user had already seen)
  * user ids are mapped correctly (the journal mixed raw id and mapped index)

Install : pip install tensorflow pandas numpy matplotlib
Run     : python Practical_4_Recommendation_System.py
          python Practical_4_Recommendation_System.py --user 10 --top_n 5
          python Practical_4_Recommendation_System.py --offline

Dataset : MovieLens 100K (100,000 ratings, 943 users, 1,682 movies) is downloaded
          automatically into ./data/ml-100k on first run (about 5 MB).
          Without internet (or with --offline) the bundled sample
          data/sample_ratings.csv + data/sample_movies.csv is used
          (200 users x 60 well-known movies, about 4,800 ratings).
"""
import os
import io
import zipfile
import argparse
import urllib.request
import numpy as np
import pandas as pd

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from tensorflow.keras import layers, Model

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "outputs")
ML100K_URL = "https://files.grouplens.org/datasets/movielens/ml-100k.zip"


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
def load_movielens():
    folder = os.path.join(DATA_DIR, "ml-100k")
    if not os.path.exists(os.path.join(folder, "u.data")):
        print("Downloading MovieLens 100K ...")
        with urllib.request.urlopen(ML100K_URL, timeout=30) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(DATA_DIR)
    ratings = pd.read_csv(os.path.join(folder, "u.data"), sep="\t",
                          names=["user_id", "item_id", "rating", "ts"])[["user_id", "item_id", "rating"]]
    movies = pd.read_csv(os.path.join(folder, "u.item"), sep="|", encoding="latin-1",
                         header=None, usecols=[0, 1], names=["item_id", "title"])
    return ratings, movies, "MovieLens 100K"


def load_sample():
    ratings = pd.read_csv(os.path.join(DATA_DIR, "sample_ratings.csv"))
    movies = pd.read_csv(os.path.join(DATA_DIR, "sample_movies.csv"))
    return ratings, movies, "bundled sample_ratings.csv"


# ----------------------------------------------------------------------------
# Model
# ----------------------------------------------------------------------------
def build_neumf(n_users, n_items, global_mean, k=32):
    u_in = layers.Input(shape=(1,), name="user")
    i_in = layers.Input(shape=(1,), name="item")
    reg = tf.keras.regularizers.l2(1e-5)

    # GMF branch
    u_gmf = layers.Flatten()(layers.Embedding(n_users, k, embeddings_regularizer=reg)(u_in))
    i_gmf = layers.Flatten()(layers.Embedding(n_items, k, embeddings_regularizer=reg)(i_in))
    gmf = layers.Multiply()([u_gmf, i_gmf])

    # MLP branch
    u_mlp = layers.Flatten()(layers.Embedding(n_users, k, embeddings_regularizer=reg)(u_in))
    i_mlp = layers.Flatten()(layers.Embedding(n_items, k, embeddings_regularizer=reg)(i_in))
    mlp = layers.Concatenate()([u_mlp, i_mlp])
    mlp = layers.Dense(64, activation="relu")(mlp)
    mlp = layers.Dropout(0.3)(mlp)
    mlp = layers.Dense(32, activation="relu")(mlp)

    # Bias terms
    u_bias = layers.Flatten()(layers.Embedding(n_users, 1)(u_in))
    i_bias = layers.Flatten()(layers.Embedding(n_items, 1)(i_in))

    x = layers.Concatenate()([gmf, mlp])
    x = layers.Dense(1)(x)
    x = layers.Add()([x, u_bias, i_bias])
    # shift to the global mean, then squash into the valid 1..5 rating range
    out = layers.Lambda(lambda t: 1.0 + 4.0 * tf.sigmoid(t + (global_mean - 3.0)),
                        output_shape=(1,))(x)

    model = Model([u_in, i_in], out)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="mse",
                  metrics=[tf.keras.metrics.RootMeanSquaredError(name="rmse")])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--user", type=int, default=1, help="original user id")
    parser.add_argument("--top_n", type=int, default=5)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    tf.random.set_seed(42)
    np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    if args.offline:
        ratings, movies, source = load_sample()
    else:
        try:
            ratings, movies, source = load_movielens()
        except Exception as err:
            print(f"MovieLens download failed ({type(err).__name__}); using bundled sample.")
            ratings, movies, source = load_sample()
    title_of = dict(zip(movies["item_id"], movies["title"]))
    print(f"Dataset: {source} | {len(ratings)} ratings | "
          f"{ratings.user_id.nunique()} users | {ratings.item_id.nunique()} items")

    # Encode raw ids -> contiguous indices
    user_ids = sorted(ratings.user_id.unique())
    item_ids = sorted(ratings.item_id.unique())
    u2idx = {u: i for i, u in enumerate(user_ids)}
    i2idx = {m: i for i, m in enumerate(item_ids)}
    idx2item = {i: m for m, i in i2idx.items()}
    ratings["u"] = ratings.user_id.map(u2idx)
    ratings["i"] = ratings.item_id.map(i2idx)

    # 80 / 20 random split
    shuffled = ratings.sample(frac=1.0, random_state=42)
    split = int(0.8 * len(shuffled))
    train, test = shuffled.iloc[:split], shuffled.iloc[split:]
    global_mean = float(train.rating.mean())

    model = build_neumf(len(user_ids), len(item_ids), global_mean)
    model.summary()
    history = model.fit([train.u.values, train.i.values], train.rating.values.astype("float32"),
                        validation_split=0.1, epochs=args.epochs, batch_size=256,
                        callbacks=[tf.keras.callbacks.EarlyStopping(
                            monitor="val_rmse", patience=8, restore_best_weights=True)],
                        verbose=2)

    pred = model.predict([test.u.values, test.i.values], verbose=0).ravel()
    rmse = np.sqrt(np.mean((pred - test.rating.values) ** 2))
    mae = np.mean(np.abs(pred - test.rating.values))
    base_rmse = np.sqrt(np.mean((global_mean - test.rating.values) ** 2))
    print(f"\nTest RMSE (NeuMF)            : {rmse:.4f}")
    print(f"Test MAE  (NeuMF)            : {mae:.4f}")
    print(f"Test RMSE (global-mean base) : {base_rmse:.4f}")

    # ---------------- Recommendations ----------------
    def recommend(raw_user, top_n):
        if raw_user not in u2idx:
            raise ValueError(f"user {raw_user} not in dataset")
        u = u2idx[raw_user]
        seen = set(ratings.loc[ratings.u == u, "i"])
        candidates = np.array([i for i in range(len(item_ids)) if i not in seen])
        scores = model.predict([np.full(len(candidates), u), candidates], verbose=0).ravel()
        best = np.argsort(scores)[::-1][:top_n]
        return [(title_of.get(idx2item[candidates[b]], idx2item[candidates[b]]), scores[b]) for b in best]

    user = args.user if args.user in u2idx else user_ids[0]
    liked = ratings[(ratings.user_id == user)].sort_values("rating", ascending=False).head(5)
    print(f"\nUser {user} rated highly:")
    for _, r in liked.iterrows():
        print(f"   {r.rating}*  {title_of.get(r.item_id, r.item_id)}")
    print(f"\nTop {args.top_n} NEW recommendations for user {user}:")
    for rank, (title, score) in enumerate(recommend(user, args.top_n), 1):
        print(f"   {rank}. {title}  (predicted rating {score:.2f})")

    plt.figure(figsize=(6, 4))
    plt.plot(history.history["rmse"], marker="o", label="train RMSE")
    plt.plot(history.history["val_rmse"], marker="o", label="validation RMSE")
    plt.xlabel("Epoch"); plt.ylabel("RMSE"); plt.title("NeuMF training"); plt.grid(True); plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "ncf_training_rmse.png"))
    plt.close()
    print(f"\nPlot saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
