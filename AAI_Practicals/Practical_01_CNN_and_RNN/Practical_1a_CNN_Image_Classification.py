"""
PRACTICAL 1(a)
Aim : Implementing an advanced deep learning algorithm - Convolutional Neural
      Network (CNN) - using TensorFlow / Keras.

Task: Classify handwritten digits (0-9) from the MNIST dataset.

Install : pip install tensorflow numpy matplotlib
Run     : python Practical_1a_CNN_Image_Classification.py
          python Practical_1a_CNN_Image_Classification.py --epochs 3   (quick run)

Dataset : Full MNIST (60,000 train / 10,000 test) is downloaded automatically by
          Keras on first run. If there is no internet, the program falls back to
          the bundled offline sample  data/mnist_5k_offline.npz  (5,000 images).
Outputs : outputs/cnn_training_curves.png, outputs/cnn_predictions.png,
          outputs/cnn_mnist_model.keras
"""
import os
import argparse
import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from tensorflow.keras import layers, models

import matplotlib
matplotlib.use("Agg")                      # works with or without a display
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
OFFLINE_DATA = os.path.join(BASE_DIR, "data", "mnist_5k_offline.npz")


def load_data():
    """Full MNIST from Keras; offline 5k sample if download is not possible."""
    try:
        (x_train, y_train), (x_test, y_test) = tf.keras.datasets.mnist.load_data()
        print("Loaded full MNIST dataset from Keras.")
    except Exception as err:                                   # no internet
        print(f"Could not download MNIST ({type(err).__name__}). "
              f"Using offline sample: {OFFLINE_DATA}")
        d = np.load(OFFLINE_DATA)
        x, y = d["x"], d["y"]
        rng = np.random.default_rng(42)
        idx = rng.permutation(len(x))
        split = int(0.8 * len(x))
        x_train, y_train = x[idx[:split]], y[idx[:split]]
        x_test, y_test = x[idx[split:]], y[idx[split:]]

    # Normalise to [0,1] and add the channel dimension -> (N, 28, 28, 1)
    x_train = (x_train.astype("float32") / 255.0)[..., np.newaxis]
    x_test = (x_test.astype("float32") / 255.0)[..., np.newaxis]
    return (x_train, y_train.astype("int64")), (x_test, y_test.astype("int64"))


def build_cnn():
    """Two Conv -> Conv -> MaxPool -> Dropout blocks followed by a dense classifier."""
    model = models.Sequential([
        layers.Input(shape=(28, 28, 1)),
        layers.Conv2D(32, 3, padding="same", activation="relu"),
        layers.Conv2D(32, 3, padding="same", activation="relu"),
        layers.MaxPooling2D(),                       # 28x28 -> 14x14
        layers.Dropout(0.25),

        layers.Conv2D(64, 3, padding="same", activation="relu"),
        layers.Conv2D(64, 3, padding="same", activation="relu"),
        layers.MaxPooling2D(),                       # 14x14 -> 7x7
        layers.Dropout(0.25),

        layers.Flatten(),
        layers.Dense(128, activation="relu"),
        layers.Dropout(0.5),
        layers.Dense(10, activation="softmax"),      # 10 digit classes
    ])
    model.compile(optimizer="adam",
                  loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch_size", type=int, default=128)
    args = parser.parse_args()

    tf.random.set_seed(42)
    np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    (x_train, y_train), (x_test, y_test) = load_data()
    print(f"Train: {x_train.shape}, Test: {x_test.shape}")

    model = build_cnn()
    model.summary()

    history = model.fit(x_train, y_train,
                        validation_split=0.1,
                        epochs=args.epochs,
                        batch_size=args.batch_size,
                        verbose=2)

    test_loss, test_acc = model.evaluate(x_test, y_test, verbose=0)
    print(f"\nCNN Test Loss     : {test_loss:.4f}")
    print(f"CNN Test Accuracy : {test_acc:.4f}")

    # Confusion matrix (plain numpy, no extra libraries)
    y_pred = np.argmax(model.predict(x_test, verbose=0), axis=1)
    cm = np.zeros((10, 10), dtype=int)
    for t, p in zip(y_test, y_pred):
        cm[t, p] += 1
    print("\nConfusion matrix (rows = true digit, cols = predicted digit):")
    print(cm)

    # Training curves
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(history.history["accuracy"], marker="o", label="train")
    ax[0].plot(history.history["val_accuracy"], marker="o", label="validation")
    ax[0].set_title("Accuracy"); ax[0].set_xlabel("Epoch"); ax[0].legend(); ax[0].grid(True)
    ax[1].plot(history.history["loss"], marker="o", label="train")
    ax[1].plot(history.history["val_loss"], marker="o", label="validation")
    ax[1].set_title("Loss"); ax[1].set_xlabel("Epoch"); ax[1].legend(); ax[1].grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "cnn_training_curves.png"))
    plt.close()

    # Sample predictions
    plt.figure(figsize=(10, 4))
    for i in range(10):
        plt.subplot(2, 5, i + 1)
        plt.imshow(x_test[i, :, :, 0], cmap="gray")
        colour = "green" if y_pred[i] == y_test[i] else "red"
        plt.title(f"True {y_test[i]} / Pred {y_pred[i]}", color=colour, fontsize=9)
        plt.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "cnn_predictions.png"))
    plt.close()

    model.save(os.path.join(OUT_DIR, "cnn_mnist_model.keras"))
    print(f"\nPlots and model saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
