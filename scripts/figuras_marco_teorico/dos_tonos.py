"""
Espectro ilustrativo del ensayo de dos tonos.

Dos tonos de igual amplitud en f1 y f2, separados df, y los productos de
intermodulación de tercer orden en 2f1 - f2 y 2f2 - f1. El nivel de los
productos se calcula con la ecuación eq:imd3 para un OIP3 15 dB por encima
de la potencia de salida por tono: IMD3 = -2 (OIP3 - Pout) = -30 dBc.

Salida: Figuras/marco_teorico/dos_tonos.pdf
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

MARGEN_OIP3 = 15.0                     # OIP3 - Pout por tono [dB]
IMD3 = -2 * MARGEN_OIP3                # [dBc]
PISO = -50.0                           # base del gráfico [dBc]
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Figuras",
                      "marco_teorico", "dos_tonos.pdf")

for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "TeX Gyre Termes",
                     "mathtext.fontset": "stix", "font.size": 11})

fig, ax = plt.subplots(figsize=(6.3, 3.8))
tonos = [(-0.5, 0.0), (0.5, 0.0)]
im3 = [(-1.5, IMD3), (1.5, IMD3)]
for x, y in tonos:
    ax.vlines(x, PISO, y, color="#1f77b4", lw=2.4)
for x, y in im3:
    ax.vlines(x, PISO, y, color="#c0392b", lw=2.4)
ax.annotate("", xy=(2.05, IMD3), xytext=(2.05, 0),
            arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.hlines([0, IMD3], [0.55, 1.55], [2.15, 2.15], colors="gray", lw=0.6, ls=":")
ax.text(2.15, IMD3 / 2, rf"IMD$_3$ = {IMD3:.0f} dBc", va="center")
ax.annotate("", xy=(-0.5, 4), xytext=(0.5, 4),
            arrowprops=dict(arrowstyle="<->", lw=0.9))
ax.text(0, 5, r"$\Delta f$", ha="center", va="bottom")
ax.set_xticks([-1.5, -0.5, 0.5, 1.5])
ax.set_xticklabels([r"$2f_1-f_2$", r"$f_1$", r"$f_2$", r"$2f_2-f_1$"])
ax.set_xlim(-2.4, 3.6)
ax.set_ylim(PISO, 12)
ax.set_ylabel("Nivel relativo a cada tono [dBc]")
ax.set_xlabel("Frecuencia")
ax.grid(True, axis="y", lw=0.4, alpha=0.5)
ax.plot([], [], color="#1f77b4", lw=2.4, label="Tonos de prueba")
ax.plot([], [], color="#c0392b", lw=2.4, label="Productos de tercer orden")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig(SALIDA)
print("Figura:", os.path.normpath(SALIDA))
