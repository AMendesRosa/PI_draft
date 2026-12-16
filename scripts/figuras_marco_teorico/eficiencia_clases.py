"""
Eficiencia de drenador teórica de las clases de operación.

Rehecho a partir de las figuras de la PS de Ernesto Monja (no se contaba con
su script). Genera, en Figuras/marco_teorico/:
  - eficiencia_angulo.png:  ecuación eq:eficiencia_theta, eficiencia en función
    del ángulo de conducción, con la zona de clase AB sombreada.
  - eficiencia_backoff.png: ecuación eq:eficiencia_backoff, eficiencia de las
    clases A y B en función del back-off de la potencia de salida.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                      "Figuras", "marco_teorico")

for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes",
                     "mathtext.fontset": "stix", "font.size": 11})


def eta(theta):
    """Eficiencia teórica para un ángulo de conducción theta [rad]."""
    return (theta - np.sin(theta)) / (
        4 * (np.sin(theta / 2) - (theta / 2) * np.cos(theta / 2)))


# ---------------- Eficiencia en función del ángulo ----------------
th_deg = np.linspace(10, 360, 701)
fig, ax = plt.subplots(figsize=(6.3, 3.6))
ax.axvspan(180, 360, color="#1f77b4", alpha=0.12, label="Clase AB")
ax.plot(th_deg, 100 * eta(np.radians(th_deg)), color="#1f77b4", lw=1.8)
for nombre, t, dx in (("Clase C", 90, 0), ("Clase B", 180, 0), ("Clase A", 360, -18)):
    y = 100 * eta(np.radians(t))
    ax.plot(t, y, "o", color="black", ms=5, zorder=5)
    ax.annotate(nombre, (t, y), xytext=(dx, 7), textcoords="offset points",
                ha="center")
ax.set_xlim(0, 365)
ax.set_ylim(0, 105)
ax.set_xlabel("Ángulo de conducción [°]")
ax.set_ylabel("Eficiencia de drenador teórica [%]")
ax.grid(True, lw=0.4, alpha=0.5)
ax.legend(loc="lower left", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(SALIDA, "eficiencia_angulo.png"), dpi=300)
plt.close(fig)

# ---------------- Eficiencia en back-off ----------------
bo = np.linspace(0, 12, 241)
r = 10 ** (-bo / 20)                    # amplitud de salida normalizada
fig, ax = plt.subplots(figsize=(6.3, 3.6))
ax.plot(bo, 100 * 0.5 * r**2, color="#1f77b4", lw=1.8, label="Clase A")
ax.plot(bo, 100 * np.pi / 4 * r, color="#ff7f0e", lw=1.8, ls="--", label="Clase B")
ax.set_xlim(0, 12)
ax.set_ylim(0, 85)
ax.set_xlabel(r"$\it{Back}$-$\it{off}$ de la potencia de salida [dB]")
ax.set_ylabel("Eficiencia de drenador teórica [%]")
ax.grid(True, lw=0.4, alpha=0.5)
ax.legend(loc="upper right", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(SALIDA, "eficiencia_backoff.png"), dpi=300)
plt.close(fig)
print("Figuras en:", os.path.normpath(SALIDA))
