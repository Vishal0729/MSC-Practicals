# A tiny adversarial neural network: linear generator + sigmoid discriminator.
import numpy as np
from pathlib import Path

rng = np.random.default_rng(42)
real = rng.normal(5, 1, 1000)
wg, bg = 0.5, 0.0   # Generator: G(z) = wg*z + bg
wd, bd = 0.2, 0.0   # Discriminator: D(x) = sigmoid(wd*x + bd)
rate_d, rate_g = 0.01, 0.03

def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -30, 30)))

for epoch in range(3000):
    batch = rng.choice(real, 64)
    z = rng.normal(size=64)
    fake = wg * z + bg
    dr, df = sigmoid(wd * batch + bd), sigmoid(wd * fake + bd)
    # Gradient of discriminator binary cross-entropy.
    grad_wd = np.mean((dr - 1) * batch + df * fake)
    grad_bd = np.mean(dr - 1 + df)
    wd -= rate_d * grad_wd
    bd -= rate_d * grad_bd
    # Non-saturating generator loss: -log(D(G(z))).
    z = rng.normal(size=64)
    fake = wg * z + bg
    derivative = (sigmoid(wd * fake + bd) - 1) * wd
    wg -= rate_g * np.mean(derivative * z)
    bg -= rate_g * np.mean(derivative)
    if (epoch + 1) % 1000 == 0:
        print(f'Epoch {epoch+1}: generated mean={bg:.2f}, scale={abs(wg):.2f}')
samples = wg * rng.normal(size=10) + bg
print('Real mean:', round(real.mean(), 2))
print('Generated samples:', samples.round(2).tolist())
np.savetxt(Path(__file__).with_name('generated_samples.csv'), samples,
           delimiter=',', header='generated_value', comments='')
