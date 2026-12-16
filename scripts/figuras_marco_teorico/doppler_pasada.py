"""
Corrimiento Doppler durante una pasada cenital de un satélite en órbita baja.

Modelo: órbita circular, pasada por el cenit de la estación, Tierra esférica
y sin rotación. Calcula la velocidad radial y el corrimiento que ve una
estación que transmite en f_u y escucha su propia señal en f_d, para un
transpondedor lineal no inversor y uno inversor (ecuación eq:doppler).

Salida: Figuras/marco_teorico/doppler_pasada.pdf y un resumen por consola.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------- Parámetros ----------------
MU = 398600.4418      # parámetro gravitacional terrestre [km^3/s^2]
R_T = 6371.0          # radio terrestre medio [km]
H = 500.0             # altura de la órbita [km]
C = 299792.458        # velocidad de la luz [km/s]
F_U = 145.9e6         # subida de ejemplo, banda de 2 m [Hz]
F_D = 435.8e6         # bajada de ejemplo, banda de 70 cm [Hz]
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Figuras",
                      "marco_teorico", "doppler_pasada.pdf")

# ---------------- Geometría de la pasada ----------------
r = R_T + H
v = np.sqrt(MU / r)                    # velocidad orbital [km/s]
w = v / r                              # velocidad angular [rad/s]
phi_h = np.arccos(R_T / r)             # ángulo central en el horizonte
t = np.linspace(-phi_h / w, phi_h / w, 2001)
phi = w * t
d = np.sqrt(r**2 + R_T**2 - 2 * r * R_T * np.cos(phi))   # distancia [km]
d_punto = r * R_T * np.sin(phi) * w / d                    # dd/dt [km/s]
beta = -d_punto / C                     # > 0 cuando se acerca

baliza = beta * F_D                     # señal generada a bordo, en f_d
no_inv = beta * (F_D + F_U)
inv = beta * (F_D - F_U)

print(f"Velocidad orbital: {v:.3f} km/s")
print(f"Duración de la pasada: {2 * phi_h / w / 60:.1f} min")
print(f"Velocidad radial máxima: {np.max(np.abs(d_punto)):.3f} km/s")
print(f"Corrimiento máx. en {F_U/1e6:.1f} MHz: {np.max(np.abs(beta)) * F_U / 1e3:.2f} kHz")
print(f"Corrimiento máx. en {F_D/1e6:.1f} MHz: {np.max(np.abs(baliza)) / 1e3:.2f} kHz")
print(f"No inversor: ±{np.max(np.abs(no_inv)) / 1e3:.2f} kHz")
print(f"Inversor:    ±{np.max(np.abs(inv)) / 1e3:.2f} kHz")

# ---------------- Figura ----------------
for f in font_manager.findSystemFonts():
    if "texgyretermes" in f.lower():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "TeX Gyre Termes",
    "mathtext.fontset": "stix",
    "font.size": 11,
})
fig, ax = plt.subplots(figsize=(6.3, 3.6))
tm = t / 60
ax.plot(tm, no_inv / 1e3, color="#c0392b", lw=1.8,
        label=r"Transpondedor no inversor: $\beta\,(f_d+f_u)$")
ax.plot(tm, baliza / 1e3, color="#7f7f7f", lw=1.4, ls="--",
        label=r"Señal generada a bordo en $f_d$: $\beta\,f_d$")
ax.plot(tm, inv / 1e3, color="#1f77b4", lw=1.8,
        label=r"Transpondedor inversor: $\beta\,(f_d-f_u)$")
ax.axhline(0, color="black", lw=0.6)
ax.axvline(0, color="black", lw=0.4, ls=":")
ax.set_xlabel("Tiempo respecto de la máxima aproximación [min]")
ax.set_ylabel("Corrimiento recibido [kHz]")
ax.set_xlim(tm[0], tm[-1])
ax.grid(True, lw=0.4, alpha=0.5)
ax.legend(loc="upper right", fontsize=9, framealpha=0.95)
fig.tight_layout()
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
fig.savefig(SALIDA)
print("Figura:", os.path.normpath(SALIDA))
