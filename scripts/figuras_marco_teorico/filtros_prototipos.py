# Genera filtros_prototipos.pdf: atenuación de los prototipos pasabajos
# Butterworth, Chebyshev (0,5 dB) y Cauer (0,5 dB / 50 dB) de orden 5, en función
# de la frecuencia normalizada a la de corte.

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy import signal

N = 5
RIZADO = 0.5          # [dB]
RECHAZO = 50.0        # [dB], solo Cauer
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                      "Figuras", "marco_teorico", "filtros_prototipos.pdf")

for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes",
                     "mathtext.fontset": "stix", "font.size": 11})

w = np.linspace(0.01, 3, 3000)
curvas = {
    f"Butterworth": signal.buttap(N),
    f"Chebyshev ({RIZADO:g} dB)".replace(".", ","): signal.cheb1ap(N, RIZADO),
    f"Cauer ({RIZADO:g} dB / {RECHAZO:g} dB)".replace(".", ","): signal.ellipap(N, RIZADO, RECHAZO),
}
estilos = [("#1f77b4", "-"), ("#c0392b", "--"), ("#2ca02c", "-.")]

fig, ax = plt.subplots(figsize=(6.3, 3.8))
for (nombre, (z, p, k)), (col, ls) in zip(curvas.items(), estilos):
    _, h = signal.freqs_zpk(z, p, k, worN=w)
    ax.plot(w, -20 * np.log10(np.abs(h)), color=col, ls=ls, lw=1.8, label=nombre)
ax.axvline(1, color="black", lw=0.6, ls=":")
ax.set_xlim(0, 3)
ax.set_ylim(80, -2)
ax.set_xlabel(r"Frecuencia normalizada $f/f_c$")
ax.set_ylabel("Atenuación [dB]")
ax.grid(True, lw=0.4, alpha=0.5)
ax.legend(loc="lower left", fontsize=9, framealpha=0.95)
ax.set_title(f"Prototipos pasabajos de orden {N}", fontsize=11)
fig.tight_layout()
fig.savefig(SALIDA)
print("Figura:", os.path.normpath(SALIDA))
