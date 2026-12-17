# Genera carta_smith_red_l.pdf: diseño sobre la Carta de Smith de una red en L
# pasabajos que transforma 12,5 ohm en 50 ohm (inductor en serie sobre r = 0,25 y
# capacitor en paralelo sobre g = 1 hasta el centro).

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

Z0, RB = 50.0, 12.5
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                      "Figuras", "marco_teorico", "carta_smith_red_l.pdf")

for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes",
                     "mathtext.fontset": "stix", "font.size": 11})


def gamma(z):
    return (z - 1) / (z + 1)


fig, ax = plt.subplots(figsize=(5.2, 5.2))
gris = dict(color="0.7", lw=0.5)
t = np.linspace(0, 2 * np.pi, 400)
ax.plot(np.cos(t), np.sin(t), color="0.3", lw=1.0)
x = np.concatenate([-np.logspace(-3, 3, 600)[::-1], np.logspace(-3, 3, 600)])
for r in (0.2, 0.5, 1, 2, 5):                      # circunferencias de r constante
    g = gamma(r + 1j * x)
    ax.plot(g.real, g.imag, **gris)
r_ = np.logspace(-3, 3, 600)
for xx in (0.2, 0.5, 1, 2, 5):                     # arcos de x constante
    for s in (1, -1):
        g = gamma(r_ + 1j * s * xx)
        ax.plot(g.real, g.imag, **gris)
ax.plot([-1, 1], [0, 0], **gris)

# Trayectoria de la red en L
Q = np.sqrt(Z0 / RB - 1)
r0 = RB / Z0
xs = Q * r0
paso1 = gamma(r0 + 1j * np.linspace(0, xs, 200))            # L en serie
y1 = 1 / (r0 + 1j * xs)
paso2 = gamma(1 / (1 + 1j * np.linspace(y1.imag, 0, 200)))  # C en paralelo
ax.plot(paso1.real, paso1.imag, color="#c0392b", lw=2.2, label="L en serie (r constante)")
ax.plot(paso2.real, paso2.imag, color="#1f77b4", lw=2.2, label="C en paralelo (g constante)")
for z, txt, off in ((r0, r"$z_B = 0{,}25$", (-6, -16)),
                    (r0 + 1j * xs, r"$0{,}25 + j0{,}433$", (-40, 8)),
                    (1, r"$z = 1$", (6, -14))):
    g = gamma(z)
    ax.plot(g.real, g.imag, "o", color="black", ms=4, zorder=5)
    ax.annotate(txt, (g.real, g.imag), xytext=off, textcoords="offset points", fontsize=10)
ax.set_aspect("equal")
ax.set_xlim(-1.05, 1.05)
ax.set_ylim(-1.05, 1.05)
ax.axis("off")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=1, fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(SALIDA, bbox_inches="tight")
print(f"Q = {Q:.3f}, Xs = {xs * Z0:.2f} ohm, Bp = {-y1.imag / Z0 * 1e3:.2f} mS")
print("Figura:", os.path.normpath(SALIDA))
