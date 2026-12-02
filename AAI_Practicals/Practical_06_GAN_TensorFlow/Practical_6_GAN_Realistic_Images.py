"""
PRACTICAL 6
Aim : Training a Generative Adversarial Network (GAN) for generating realistic
      images.

Model : DCGAN (Deep Convolutional GAN) in TensorFlow 2 / Keras, trained on MNIST
        handwritten digits (28x28 grayscale).
          Generator     : noise(100) -> Dense -> 7x7x128 -> ConvT 14x14 -> ConvT 28x28 (tanh)
          Discriminator : 28x28 -> Conv(64, s2) -> Conv(128, s2) -> Dense(1) (logit)

Improvements over the journal code:
  * custom training step with tf.GradientTape - the journal's
    "discriminator.trainable = False" + train_on_batch pattern does not freeze
    weights reliably in Keras 3 and is very slow (generator.predict every step)
  * real epochs over the full dataset (journal "epochs=10000" were single batches)
  * from_logits BCE loss (numerically stable), label smoothing for real images
  * fixed noise vector -> the same 16 digits are shown improving every epoch
  * saves image grids, a loss curve and the trained generator

Install : pip install tensorflow numpy matplotlib
Run     : python Practical_6_GAN_Realistic_Images.py               (default 20 epochs)
          python Practical_6_GAN_Realistic_Images.py --epochs 3     (quick run)

Dataset : full MNIST (60,000) downloaded automatically by Keras; without internet
          the bundled  data/mnist_5k_offline.npz  (5,000 images) is used.
Outputs : outputs/gan_epoch_XXX.png, outputs/gan_losses.png, outputs/generator.keras
"""
import os
import time
import argparse
import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import tensorflow as tf
from tensorflow.keras import layers

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "outputs")
OFFLINE_DATA = os.path.join(BASE_DIR, "data", "mnist_5k_offline.npz")
LATENT_DIM = 100


def load_images():
    try:
        (x, _), _ = tf.keras.datasets.mnist.load_data()
        print("Loaded full MNIST (60,000 images).")
    except Exception as err:
        print(f"MNIST download failed ({type(err).__name__}); using {OFFLINE_DATA}")
        x = np.load(OFFLINE_DATA)["x"]
    x = (x.astype("float32") - 127.5) / 127.5          # scale to [-1, 1] for tanh
    return x[..., np.newaxis]


def build_generator():
    return tf.keras.Sequential([
        layers.Input(shape=(LATENT_DIM,)),
        layers.Dense(7 * 7 * 128, use_bias=False),
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Reshape((7, 7, 128)),
        layers.Conv2DTranspose(128, 4, strides=2, padding="same", use_bias=False),   # 14x14
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Conv2DTranspose(64, 4, strides=2, padding="same", use_bias=False),    # 28x28
        layers.BatchNormalization(),
        layers.LeakyReLU(0.2),
        layers.Conv2D(1, 3, padding="same", activation="tanh"),
    ], name="generator")


def build_discriminator():
    return tf.keras.Sequential([
        layers.Input(shape=(28, 28, 1)),
        layers.Conv2D(64, 4, strides=2, padding="same"),     # 14x14
        layers.LeakyReLU(0.2),
        layers.Dropout(0.3),
        layers.Conv2D(128, 4, strides=2, padding="same"),    # 7x7
        layers.LeakyReLU(0.2),
        layers.Dropout(0.3),
        layers.Flatten(),
        layers.Dense(1),                                     # logit (real vs fake)
    ], name="discriminator")


class GAN:
    def __init__(self):
        self.generator = build_generator()
        self.discriminator = build_discriminator()
        self.g_opt = tf.keras.optimizers.Adam(2e-4, beta_1=0.5)
        self.d_opt = tf.keras.optimizers.Adam(2e-4, beta_1=0.5)
        self.bce = tf.keras.losses.BinaryCrossentropy(from_logits=True)

    @tf.function
    def train_step(self, real_images):
        batch = tf.shape(real_images)[0]
        noise = tf.random.normal([batch, LATENT_DIM])
        with tf.GradientTape() as g_tape, tf.GradientTape() as d_tape:
            fake_images = self.generator(noise, training=True)
            real_logits = self.discriminator(real_images, training=True)
            fake_logits = self.discriminator(fake_images, training=True)

            # Discriminator: real -> 0.9 (label smoothing), fake -> 0
            d_loss = (self.bce(tf.ones_like(real_logits) * 0.9, real_logits)
                      + self.bce(tf.zeros_like(fake_logits), fake_logits))
            # Generator: wants the discriminator to say "real" for fakes
            g_loss = self.bce(tf.ones_like(fake_logits), fake_logits)

        d_grads = d_tape.gradient(d_loss, self.discriminator.trainable_variables)
        g_grads = g_tape.gradient(g_loss, self.generator.trainable_variables)
        self.d_opt.apply_gradients(zip(d_grads, self.discriminator.trainable_variables))
        self.g_opt.apply_gradients(zip(g_grads, self.generator.trainable_variables))

        d_acc = 0.5 * (tf.reduce_mean(tf.cast(real_logits > 0, tf.float32))
                       + tf.reduce_mean(tf.cast(fake_logits < 0, tf.float32)))
        return d_loss, g_loss, d_acc


def save_grid(generator, noise, path, title):
    images = generator(noise, training=False).numpy()
    images = (images + 1) / 2.0                               # back to [0, 1]
    n = int(np.sqrt(len(images)))
    plt.figure(figsize=(5, 5))
    for i in range(n * n):
        plt.subplot(n, n, i + 1)
        plt.imshow(images[i, :, :, 0], cmap="gray")
        plt.axis("off")
    plt.suptitle(title)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch_size", type=int, default=128)
    args = parser.parse_args()

    tf.random.set_seed(42)
    np.random.seed(42)
    os.makedirs(OUT_DIR, exist_ok=True)

    x_train = load_images()
    dataset = (tf.data.Dataset.from_tensor_slices(x_train)
               .shuffle(len(x_train), seed=42)
               .batch(args.batch_size, drop_remainder=True)
               .prefetch(tf.data.AUTOTUNE))

    gan = GAN()
    gan.generator.summary()
    gan.discriminator.summary()
    fixed_noise = tf.random.normal([16, LATENT_DIM], seed=7)
    save_grid(gan.generator, fixed_noise, os.path.join(OUT_DIR, "gan_epoch_000.png"),
              "Before training")

    hist = {"d": [], "g": []}
    for epoch in range(1, args.epochs + 1):
        start = time.time()
        d_losses, g_losses, d_accs = [], [], []
        for real in dataset:
            d_loss, g_loss, d_acc = gan.train_step(real)
            d_losses.append(float(d_loss)); g_losses.append(float(g_loss)); d_accs.append(float(d_acc))
        hist["d"].append(np.mean(d_losses)); hist["g"].append(np.mean(g_losses))
        print(f"Epoch {epoch:3d}/{args.epochs} [D loss: {hist['d'][-1]:.4f} | "
              f"D accuracy: {100 * np.mean(d_accs):.1f}%] [G loss: {hist['g'][-1]:.4f}] "
              f"({time.time() - start:.1f}s)")
        save_grid(gan.generator, fixed_noise,
                  os.path.join(OUT_DIR, f"gan_epoch_{epoch:03d}.png"), f"Epoch {epoch}")

    plt.figure(figsize=(7, 4))
    plt.plot(range(1, args.epochs + 1), hist["d"], marker="o", label="Discriminator")
    plt.plot(range(1, args.epochs + 1), hist["g"], marker="o", label="Generator")
    plt.xlabel("Epoch"); plt.ylabel("Loss"); plt.title("GAN training losses")
    plt.legend(); plt.grid(True); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "gan_losses.png"))
    plt.close()

    gan.generator.save(os.path.join(OUT_DIR, "generator.keras"))
    print(f"\nGenerated image grids, loss curve and generator saved in: {OUT_DIR}")


if __name__ == "__main__":
    main()
