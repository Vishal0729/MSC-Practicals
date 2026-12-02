"""
PRACTICAL 9
Aim : Experiment with neural networks like GANs (Generative Adversarial
      Networks) using PyTorch to generate new images based on a dataset of images.

Model : DCGAN in PyTorch trained on MNIST.
          Generator     : z(100) -> ConvTranspose layers -> 1x28x28 image (tanh)
          Discriminator : 1x28x28 -> Conv layers -> real/fake logit

Improvements over the journal code:
  * convolutional GAN (DCGAN) instead of fully-connected layers -> sharper digits
  * BCEWithLogitsLoss (numerically stable) + one-sided label smoothing
  * DCGAN weight initialisation (normal 0, 0.02) - standard practice
  * GPU used automatically if available, otherwise CPU
  * fixed noise -> the same 64 samples saved after EVERY epoch so progress is visible
  * loss curve saved; --generate mode loads generator.pth and creates new images
  * works offline with the bundled MNIST sample

Install : pip install torch torchvision matplotlib numpy
Run     : python Practical_9_GAN_PyTorch_Image_Generation.py              (default 15 epochs)
          python Practical_9_GAN_PyTorch_Image_Generation.py --epochs 3    (quick run)
          python Practical_9_GAN_PyTorch_Image_Generation.py --generate    (use saved model)

Dataset : MNIST downloaded by torchvision into ./data on first run; without internet
          the bundled  data/mnist_5k_offline.npz  (5,000 images) is used.
Outputs : generated_images/epoch_XXX.png, generated_images/loss_curve.png,
          generated_images/new_samples.png, generator.pth, discriminator.pth
"""
import os
import time
import argparse
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import torchvision.utils as vutils

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUT_DIR = os.path.join(BASE_DIR, "generated_images")
OFFLINE_DATA = os.path.join(DATA_DIR, "mnist_5k_offline.npz")
LATENT = 100


# ---------------------------------------------------------------- models
class Generator(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.ConvTranspose2d(LATENT, 256, 7, 1, 0, bias=False),   # 1x1  -> 7x7
            nn.BatchNorm2d(256), nn.ReLU(True),
            nn.ConvTranspose2d(256, 128, 4, 2, 1, bias=False),      # 7x7  -> 14x14
            nn.BatchNorm2d(128), nn.ReLU(True),
            nn.ConvTranspose2d(128, 64, 4, 2, 1, bias=False),       # 14x14 -> 28x28
            nn.BatchNorm2d(64), nn.ReLU(True),
            nn.Conv2d(64, 1, 3, 1, 1),
            nn.Tanh(),                                              # pixels in [-1, 1]
        )

    def forward(self, z):
        return self.net(z.view(-1, LATENT, 1, 1))


class Discriminator(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 64, 4, 2, 1), nn.LeakyReLU(0.2, True),                  # -> 14x14
            nn.Conv2d(64, 128, 4, 2, 1, bias=False), nn.BatchNorm2d(128),
            nn.LeakyReLU(0.2, True),                                             # -> 7x7
            nn.Flatten(),
            nn.Dropout(0.3),
            nn.Linear(128 * 7 * 7, 1),                                           # logit
        )

    def forward(self, x):
        return self.net(x)


def weights_init(m):
    if isinstance(m, (nn.Conv2d, nn.ConvTranspose2d, nn.Linear)):
        nn.init.normal_(m.weight, 0.0, 0.02)
        if m.bias is not None:
            nn.init.zeros_(m.bias)
    elif isinstance(m, nn.BatchNorm2d):
        nn.init.normal_(m.weight, 1.0, 0.02)
        nn.init.zeros_(m.bias)


# ---------------------------------------------------------------- data
def load_data(batch_size):
    try:
        import torchvision
        import torchvision.transforms as T
        ds = torchvision.datasets.MNIST(
            root=DATA_DIR, train=True, download=True,
            transform=T.Compose([T.ToTensor(), T.Normalize((0.5,), (0.5,))]))
        print(f"Loaded MNIST via torchvision ({len(ds)} images).")
    except Exception as err:
        print(f"torchvision MNIST unavailable ({type(err).__name__}); using {OFFLINE_DATA}")
        x = np.load(OFFLINE_DATA)["x"].astype(np.float32) / 255.0
        x = (x - 0.5) / 0.5
        ds = TensorDataset(torch.from_numpy(x).unsqueeze(1), torch.zeros(len(x)))
    return DataLoader(ds, batch_size=batch_size, shuffle=True, drop_last=True)


# ---------------------------------------------------------------- training
def train(epochs, batch_size, lr, device):
    os.makedirs(OUT_DIR, exist_ok=True)
    loader = load_data(batch_size)
    G, D = Generator().to(device), Discriminator().to(device)
    G.apply(weights_init); D.apply(weights_init)

    criterion = nn.BCEWithLogitsLoss()
    opt_g = optim.Adam(G.parameters(), lr=lr, betas=(0.5, 0.999))
    opt_d = optim.Adam(D.parameters(), lr=lr, betas=(0.5, 0.999))
    fixed_noise = torch.randn(64, LATENT, device=device)
    g_hist, d_hist = [], []

    for epoch in range(1, epochs + 1):
        start, g_sum, d_sum, d_real_sum, d_fake_sum = time.time(), 0.0, 0.0, 0.0, 0.0
        G.train(); D.train()
        for i, (real, _) in enumerate(loader, 1):
            real = real.to(device)
            b = real.size(0)
            real_t = torch.full((b, 1), 0.9, device=device)   # label smoothing
            fake_t = torch.zeros(b, 1, device=device)

            # ---- 1. Discriminator: maximise log D(x) + log(1 - D(G(z)))
            fake = G(torch.randn(b, LATENT, device=device))
            out_real, out_fake = D(real), D(fake.detach())
            loss_d = criterion(out_real, real_t) + criterion(out_fake, fake_t)
            opt_d.zero_grad(); loss_d.backward(); opt_d.step()

            # ---- 2. Generator: maximise log D(G(z))
            loss_g = criterion(D(fake), torch.ones(b, 1, device=device))
            opt_g.zero_grad(); loss_g.backward(); opt_g.step()

            g_sum += loss_g.item(); d_sum += loss_d.item()
            d_real_sum += torch.sigmoid(out_real).mean().item()
            d_fake_sum += torch.sigmoid(out_fake).mean().item()
            if i % 200 == 0:
                print(f"  Epoch [{epoch}/{epochs}] Step [{i}/{len(loader)}] "
                      f"D Loss: {loss_d.item():.4f}  G Loss: {loss_g.item():.4f}")

        n = len(loader)
        g_hist.append(g_sum / n); d_hist.append(d_sum / n)
        print(f"Epoch [{epoch}/{epochs}]  D Loss: {d_hist[-1]:.4f}  G Loss: {g_hist[-1]:.4f}  "
              f"D(x): {d_real_sum / n:.2f}  D(G(z)): {d_fake_sum / n:.2f}  ({time.time() - start:.1f}s)")

        G.eval()
        with torch.no_grad():
            samples = G(fixed_noise).cpu()
        path = os.path.join(OUT_DIR, f"epoch_{epoch:03d}.png")
        vutils.save_image(samples, path, nrow=8, normalize=True, value_range=(-1, 1))
        print(f"  Generated images saved to {path}")

    torch.save(G.state_dict(), os.path.join(BASE_DIR, "generator.pth"))
    torch.save(D.state_dict(), os.path.join(BASE_DIR, "discriminator.pth"))
    print("Models saved as 'generator.pth' and 'discriminator.pth'")

    plt.figure(figsize=(7, 4))
    plt.plot(range(1, epochs + 1), d_hist, marker="o", label="Discriminator")
    plt.plot(range(1, epochs + 1), g_hist, marker="o", label="Generator")
    plt.xlabel("Epoch"); plt.ylabel("Loss"); plt.title("PyTorch GAN losses")
    plt.grid(True); plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "loss_curve.png")); plt.close()


def generate_new(device, n=64):
    path = os.path.join(BASE_DIR, "generator.pth")
    if not os.path.exists(path):
        raise FileNotFoundError("generator.pth not found - train first")
    G = Generator().to(device)
    G.load_state_dict(torch.load(path, map_location=device))
    G.eval()
    with torch.no_grad():
        imgs = G(torch.randn(n, LATENT, device=device)).cpu()
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "new_samples.png")
    vutils.save_image(imgs, out, nrow=8, normalize=True, value_range=(-1, 1))
    print(f"{n} brand-new images generated from random noise -> {out}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--generate", action="store_true", help="only generate using generator.pth")
    args = parser.parse_args()

    torch.manual_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    if not args.generate:
        train(args.epochs, args.batch_size, args.lr, device)
    generate_new(device)


if __name__ == "__main__":
    main()
