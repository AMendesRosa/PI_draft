# Genera saw_bvd.pdf: módulo de la impedancia de un resonador SAW de 435,7 MHz
# (modelo BVD, valores del HDR435.7M), sin compensar y con un inductor en paralelo
# que resuena con C0.

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

F0, R1, L1, C0, Q_LP = 435.7e6, 18.0, 86e-6, 2e-12, 60.0
C1 = 1 / ((2 * np.pi * F0) ** 2 * L1)
LP = 1 / ((2 * np.pi * F0) ** 2 * C0)
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                      "Figuras", "marco_teorico", "saw_bvd.pdf")

for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes",
                     "mathtext.fontset": "stix", "font.size": 11})

f = np.linspace(F0 - 600e3, F0 + 600e3, 6001)
w = 2 * np.pi * f
Zm = R1 + 1j * w * L1 + 1 / (1j * w * C1)          # rama de movimiento
Y0 = 1j * w * C0
Zsin = 1 / (1 / Zm + Y0)
Ylp = 1 / (w * LP / Q_LP + 1j * w * LP)
Zcon = 1 / (1 / Zm + Y0 + Ylp)
fs = 1 / (2 * np.pi * np.sqrt(L1 * C1))
fp = fs * np.sqrt(1 + C1 / C0)
print(f"C1 = {C1 * 1e15:.4f} fF, Lp = {LP * 1e9:.1f} nH")
print(f"fs = {fs / 1e6:.4f} MHz, fp = {fp / 1e6:.4f} MHz, fp - fs = {(fp - fs) / 1e3:.1f} kHz")
print(f"Qu = {2 * np.pi * fs * L1 / R1:.0f}")

fig, ax = plt.subplots(figsize=(6.3, 3.8))
df = (f - F0) / 1e3
ax.semilogy(df, np.abs(Zsin), color="#c0392b", lw=1.8, label="Sin compensar")
ax.semilogy(df, np.abs(Zcon), color="#1f77b4", lw=1.8, ls="--",
            label=r"Con $L_p$ en paralelo (resuena con $C_0$)")
for fr, nombre in ((fs, r"$f_s$"), (fp, r"$f_p$")):
    ax.axvline((fr - F0) / 1e3, color="black", lw=0.6, ls=":")
    ax.text((fr - F0) / 1e3 + 8, 1.2e4, nombre)
ax.set_xlabel(r"Frecuencia respecto de 435,7 MHz [kHz]")
ax.set_ylabel(r"$|Z|$ [$\Omega$]")
ax.set_xlim(df[0], df[-1])
ax.set_ylim(5, 3e4)
ax.grid(True, which="both", lw=0.4, alpha=0.4)
ax.legend(loc="lower left", fontsize=9, framealpha=0.95)
fig.tight_layout()
fig.savefig(SALIDA)
print("Figura:", os.path.normpath(SALIDA))
