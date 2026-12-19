# Simula el filtro de entrada completo tal como queda en la cadena: preselector
# LC, atenuador en π de 3 dB, N resonadores SAW compensados en serie y GALI-1+
# (parámetros S medidos). Calcula ganancia, ancho de banda a -3 dB, ancho de
# banda de ruido, ruido a la salida, rechazo de espurias y adaptación, y guarda
# en resultados/ el resumen y la figura.

import glob
import os

import matplotlib.pyplot as plt
import numpy as np

# =====================================================================
# PARÁMETROS (cambiar acá)
# =====================================================================
# --- Plan de frecuencias (transponder inversor: f_down = f_OL - f_up) ---
F_UP = 145.95e6         # centro de la subida [Hz]
F_DOWN = 435.72e6       # centro de la bajada [Hz] (= frecuencia del resonador)

# --- Resonadores SAW (HDR435.7M) ---
N_RES = 3               # cantidad de resonadores en serie
L1 = 86e-6              # inductancia de movimiento [H]
R1 = 18.0               # resistencia de movimiento [ohm]
C0 = 2.0e-12            # capacidad estática [F]
LP = 68e-9              # bobina de compensación en paralelo [H]
Q_LP = 60               # Q de la bobina de compensación

# --- Pasabanda LC (valores de la Tabla del preselector) ---
LC_CE = 1.431e-12       # capacitores de entrada y salida, en serie [F]
LC_CC = [0.256e-12, 0.256e-12]                    # acoples, en serie [F]
LC_CRES = [4.431e-12, 5.553e-12, 4.431e-12]       # capacitores a masa [F]
LC_L = 22e-9            # bobina de cada resonador [H]
LC_RL = 1.0             # resistencia en serie con cada bobina [ohm]

# --- Atenuador en π ---
PAD_RP = 300.0          # resistencias a masa [ohm]
PAD_RS = 18.0           # resistencia en serie [ohm]

# --- GALI-1+ ---
GALI_S2P = "simulaciones/filtro_entrada/filtro_entrada_completo/GALI1_40mA_25C.s2p"

# --- Datos de la cadena ---
Z0 = 50.0
N0_INT = -102.3         # densidad de ruido en la interfaz [dBm/Hz]
G_NETA = 69.1           # ganancia neta máxima entre la interfaz y la antena [dB]
P_DEBIL = -39.1         # señal más débil en la interfaz [dBm]
SPAN_RUIDO = 10e6       # ± span para integrar el ancho de banda de ruido [Hz]

CARPETA = "simulaciones/filtro_entrada/resultados"
# =====================================================================

F_OL = F_DOWN + F_UP
ESPURIAS = {
    "Subida (f_up)": F_UP,
    "Oscilador local": F_OL,
    "Banda lateral superior (f_OL + f_up)": F_OL + F_UP,
}


# ---------------- Matrices ABCD ----------------
def _one(f):
    return np.ones_like(f, dtype=complex), np.zeros_like(f, dtype=complex)


def serie(f, Z):
    o, z = _one(f)
    return np.array([[o, Z * o], [z, o]])


def derivacion(f, Y):
    o, z = _one(f)
    return np.array([[o, z], [Y * o, o]])


def mul(*Ms):
    T = Ms[0]
    for M in Ms[1:]:
        T = np.einsum("ij...,jk...->ik...", T, M)
    return T


def parametros_s(T):
    A, B, C, D = T[0, 0], T[0, 1], T[1, 0], T[1, 1]
    den = A + B / Z0 + C * Z0 + D
    s11 = (A + B / Z0 - C * Z0 - D) / den
    s21 = 2 / den
    s22 = (-A + B / Z0 - C * Z0 + D) / den
    return s11, s21, s22


def db(x):
    return 20 * np.log10(np.abs(x))


# ---------------- Bloques ----------------
C1 = 1 / ((2 * np.pi * F_DOWN) ** 2 * L1)


def saw(f):
    w = 2 * np.pi * f
    zm = R1 + 1j * w * L1 + 1 / (1j * w * C1)
    y = 1 / zm + 1j * w * C0 + 1 / (w * LP / Q_LP + 1j * w * LP)
    return mul(*[serie(f, 1 / y)] * N_RES)


def lc(f):
    w = 2 * np.pi * f
    bloques = [serie(f, 1 / (1j * w * LC_CE))]
    for k, cres in enumerate(LC_CRES):
        bloques.append(derivacion(f, 1 / (LC_RL + 1j * w * LC_L) + 1j * w * cres))
        if k < len(LC_CC):
            bloques.append(serie(f, 1 / (1j * w * LC_CC[k])))
    bloques.append(serie(f, 1 / (1j * w * LC_CE)))
    return mul(*bloques)


def atenuador(f):
    return mul(derivacion(f, 1 / PAD_RP), serie(f, PAD_RS),
               derivacion(f, 1 / PAD_RP))


def leer_s2p(patron):
    rutas = glob.glob(patron) or glob.glob(patron[:-3] + "S2P")
    if not rutas:
        raise SystemExit(f"No se encontró '{patron}'")
    unidad, filas = 1e6, []
    with open(rutas[0], encoding="latin-1") as fh:
        for linea in fh:
            s = linea.strip()
            if not s or s.startswith("!"):
                continue
            if s.startswith("#"):
                unidad = {"HZ": 1, "KHZ": 1e3, "MHZ": 1e6,
                          "GHZ": 1e9}[s[1:].upper().split()[0]]
                continue
            filas.append([float(x) for x in s.split()[:9]])
    a = np.array(filas)
    return a[:, 0] * unidad, a[:, 1:]


F_GALI, D_GALI = leer_s2p(GALI_S2P)


def gali(f):
    """Matriz ABCD del GALI-1+, con interpolación lineal de módulo y fase."""
    S = []
    for k in range(4):
        mod = np.interp(f, F_GALI, 10 ** (D_GALI[:, 2 * k] / 20))
        fase = np.interp(f, F_GALI, np.unwrap(np.radians(D_GALI[:, 2 * k + 1])))
        S.append(mod * np.exp(1j * fase))
    s11, s21, s12, s22 = S
    A = ((1 + s11) * (1 - s22) + s12 * s21) / (2 * s21)
    B = Z0 * ((1 + s11) * (1 + s22) - s12 * s21) / (2 * s21)
    C = ((1 - s11) * (1 - s22) - s12 * s21) / (2 * s21 * Z0)
    D = ((1 - s11) * (1 + s22) + s12 * s21) / (2 * s21)
    return np.array([[A, B], [C, D]])


def completo(f):
    return parametros_s(mul(lc(f), atenuador(f), saw(f), gali(f)))


# ---------------- Métricas ----------------
integrar = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
f = np.linspace(F_DOWN - SPAN_RUIDO, F_DOWN + SPAN_RUIDO, 2_000_001)
s11, s21, s22 = completo(f)
g = db(s21)
pk, fpk = g.max(), f[g.argmax()]
banda = f[g > pk - 3]
bw3 = banda.max() - banda.min()
enbw = integrar(10 ** ((g - pk) / 10), f)
rl_in0, g0, rl_out0 = (db(x)[0] for x in completo(np.array([F_DOWN])))


def rel(fx):
    return db(completo(np.array([fx]))[1])[0] - pk


fw = np.linspace(F_DOWN + 20e6, 600e6, 200_001)
gw = db(completo(fw)[1])
pn_int = N0_INT + 10 * np.log10(enbw)
pn_out = pn_int + G_NETA
sn = P_DEBIL - pn_int

# ---------------- Resumen ----------------
os.makedirs(CARPETA, exist_ok=True)
lineas = []


def out(s=""):
    print(s)
    lineas.append(s)


out("=== Filtro de entrada completo: LC + atenuador + "
    f"{N_RES} SAW + GALI-1+ (cálculo propio) ===")
out(f"Ganancia en {F_DOWN/1e6:.2f} MHz: {g0:+.2f} dB | máxima {pk:+.2f} dB "
    f"en {fpk/1e6:.4f} MHz")
out(f"BW -3 dB {bw3/1e3:.0f} kHz | caída ±50 kHz {rel(F_DOWN-50e3):.1f} / "
    f"{rel(F_DOWN+50e3):.1f} dB")
out(f"Ancho de banda de ruido (±{SPAN_RUIDO/1e6:.0f} MHz) {enbw/1e3:.0f} kHz | "
    f"ruido a la salida {pn_out:.1f} dBm ({10**(pn_out/10):.0f} mW)")
out(f"Señal más débil: S/N {sn:.1f} dB, se lleva el "
    f"{100/(1+10**(-sn/10)):.0f} % de la potencia con ALC")
out("Rechazo: " + " | ".join(f"{k}: {rel(v):.1f} dB" for k, v in ESPURIAS.items())
    + f" | peor entre f0+20 MHz y 600 MHz: {gw.max()-pk:.1f} dB "
      f"en {fw[gw.argmax()]/1e6:.1f} MHz | en f0-20 MHz: {rel(F_DOWN-20e6):.1f} dB")
out(f"Adaptación en {F_DOWN/1e6:.2f} MHz: S11 {rl_in0:.1f} dB | S22 {rl_out0:.1f} dB")
with open(os.path.join(CARPETA, "resumen_completo.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")

# ---------------- Figura ----------------
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
fz = np.linspace(F_DOWN - 1e6, F_DOWN + 1e6, 20001)
a11, a21, a22 = completo(fz)
ax[0].plot((fz - F_DOWN) / 1e3, db(a21), label="Ganancia (S21)")
ax[0].plot((fz - F_DOWN) / 1e3, db(a11), "--", label="S11")
ax[0].plot((fz - F_DOWN) / 1e3, db(a22), ":", label="S22")
ax[0].axvspan(-50, 50, alpha=0.15, label="Ventana de 100 kHz")
ax[0].set(xlabel=f"Desvío respecto de {F_DOWN/1e6:.2f} MHz [kHz]",
          ylabel="[dB]", ylim=(-40, 5), title="Banda de paso")
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=8)
fa = np.linspace(60e6, 1000e6, 188001)
ax[1].plot(fa / 1e6, db(completo(fa)[1]), label="Ganancia (S21)")
for fx in ESPURIAS.values():
    ax[1].axvline(fx / 1e6, color="gray", lw=0.6)
ax[1].set(xlabel="Frecuencia [MHz]", ylabel="|S21| [dB]", ylim=(-160, 5),
          title="Banda ancha")
ax[1].grid(alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(CARPETA, "filtro_completo.png"), dpi=150)
out()
out(f"Resumen y figura guardados en la carpeta '{CARPETA}/'")
