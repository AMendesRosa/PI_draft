"""
Filtro de entrada de la cadena de amplificación:
pasabanda LC (Chebyshev, acople capacitivo) + N resonadores SAW en serie.

Calcula y grafica, para las configuraciones
  - LC solo
  - SAW solos
  - LC + SAW conectados directo
  - LC + SAW aislados (etapa activa ideal entre ambos: S12 = 0, 50 ohm)
la pérdida, el ancho de banda a -3 dB, la caída en ±50 kHz, el ancho de banda
de ruido, el ruido a la salida, el umbral del detector y el rechazo de las
espurias de la etapa previa.

Modelos:
  - Resonador SAW: Butterworth-Van Dyke (BVD), datos Shoulder HDR435.7M S3,
    con bobina de compensación de C0 en paralelo (con pérdidas).
  - Pasabanda LC: prototipo Chebyshev, resonadores LC a masa acoplados por
    capacitores (inversores J, Matthaei, Young y Jones, 1964).

Uso:  python sim_filtro_entrada.py
Requiere: numpy y matplotlib (pip install numpy matplotlib)
Salidas: carpeta resultados/ con resumen.txt y figuras .png
"""
import os
import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# PARÁMETROS (cambiar acá)
# =====================================================================
# --- Plan de frecuencias (transponder inversor: f_down = f_OL - f_up) ---
F_UP = 145.95e6         # centro de la subida [Hz]
F_DOWN = 435.72e6       # centro de la bajada [Hz] (= frecuencia del resonador)

# --- Resonadores SAW (HDR435.7M S3) ---
N_RES = 3               # cantidad de resonadores en serie
L1 = 86e-6              # inductancia de movimiento [H]
R1 = 18.0               # resistencia de movimiento [ohm] (26 = peor caso)
C0 = 2.0e-12            # capacidad estática [F]
LP = 68e-9              # bobina de compensación en paralelo [H] (None = sin compensar)
Q_LP = 60               # Q de la bobina de compensación

# --- Pasabanda LC ---
LC_BW = 20e6            # ancho de banda [Hz]
LC_ORDEN = 3            # orden (3 o 5)
LC_L = 22e-9            # bobina de cada resonador [H]
LC_Q = 60               # Q de las bobinas del LC

# --- Datos de la cadena (borrador del PI) ---
Z0 = 50.0
N0_INT = -102.3         # densidad de ruido en la interfaz [dBm/Hz] (Cap. 6)
G_NETA = 69.1           # ganancia neta máxima [dB] (72,1 - 3, Cap. 8)
P_DEBIL = -39.1         # señal más débil en la interfaz [dBm] (Cap. 6)
G_PREVIA = 70.9         # ganancia de la etapa previa hasta la interfaz [dB]
MARGEN_DET = 6.0        # margen del umbral del detector sobre el ruido [dB]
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
    return np.array([[o, Z], [z, o]])


def derivacion(f, Y):
    o, z = _one(f)
    return np.array([[o, z], [Y, o]])


def mul(A, B):
    return np.einsum("ij...,jk...->ik...", A, B)


def s21(T):
    A, B, C, D = T[0, 0], T[0, 1], T[1, 0], T[1, 1]
    return 2 / (A + B / Z0 + C * Z0 + D)


def db(x):
    return 20 * np.log10(np.abs(x))


# ---------------- Resonadores SAW ----------------
C1 = 1 / ((2 * np.pi * F_DOWN) ** 2 * L1)


def saw(f):
    w = 2 * np.pi * f
    zm = R1 + 1j * w * L1 + 1 / (1j * w * C1)
    y = 1 / zm + 1j * w * C0
    if LP is not None:
        y = y + 1 / (w * LP / Q_LP + 1j * w * LP)
    T = None
    for _ in range(N_RES):
        M = serie(f, 1 / y)
        T = M if T is None else mul(T, M)
    return T


# ---------------- Pasabanda LC ----------------
G_CHEB = {3: [1, 1.0316, 1.1474, 1.0316, 1],                 # 0,1 dB
          5: [1, 1.1468, 1.3712, 1.9750, 1.3712, 1.1468, 1]}


def diseno_lc():
    w0 = 2 * np.pi * F_DOWN
    D = LC_BW / F_DOWN
    g = G_CHEB[LC_ORDEN]
    N = LC_ORDEN
    G0 = 1 / Z0
    Cr = 1 / (w0 ** 2 * LC_L)
    b = w0 * Cr
    J = ([np.sqrt(G0 * b * D / (g[0] * g[1]))]
         + [D * b / np.sqrt(g[k] * g[k + 1]) for k in range(1, N)]
         + [np.sqrt(G0 * b * D / (g[N] * g[N + 1]))])
    Ce = J[0] / (w0 * np.sqrt(1 - (J[0] * Z0) ** 2))
    Cep = Ce / (1 + (w0 * Ce * Z0) ** 2)
    Cc = [j / w0 for j in J[1:-1]]
    Cres = []
    for k in range(N):
        izq = Cep if k == 0 else Cc[k - 1]
        der = Cep if k == N - 1 else Cc[k]
        Cres.append(Cr - izq - der)
    return Ce, Cc, Cres


CE, CC, CRES = diseno_lc()
R_LC = 2 * np.pi * F_DOWN * LC_L / LC_Q


def lc(f):
    w = 2 * np.pi * f
    T = serie(f, 1 / (1j * w * CE))
    for k in range(LC_ORDEN):
        T = mul(T, derivacion(f, 1 / (R_LC + 1j * w * LC_L) + 1j * w * CRES[k]))
        if k < LC_ORDEN - 1:
            T = mul(T, serie(f, 1 / (1j * w * CC[k])))
    return mul(T, serie(f, 1 / (1j * w * CE)))


# ---------------- Configuraciones (respuesta en dB) ----------------
def resp(f, cual):
    if cual == "LC solo":
        return db(s21(lc(f)))
    if cual == "SAW solos":
        return db(s21(saw(f)))
    if cual == "LC + SAW directo":
        return db(s21(mul(lc(f), saw(f))))
    if cual == "LC + SAW aislados":
        return db(s21(lc(f))) + db(s21(saw(f)))
    raise ValueError(cual)


CONFIGS = ["LC solo", "SAW solos", "LC + SAW directo", "LC + SAW aislados"]


def metricas(cual):
    # El LC solo es mucho más ancho que SPAN_RUIDO: se integra en ±2·LC_BW.
    span = 2 * LC_BW if cual == "LC solo" else SPAN_RUIDO
    f = np.linspace(F_DOWN - span, F_DOWN + span, 2_000_001)
    d = resp(f, cual)
    pk = d.max()
    fpk = f[d.argmax()]
    b = f[d > pk - 3]
    bw3 = b.max() - b.min()
    p = 10 ** ((d - pk) / 10)
    integrar = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    enbw = integrar(p, f)

    def rel(fx):
        return resp(np.array([fx]), cual)[0] - pk

    # Peor rechazo por encima de la banda del LC (ahí aparecen las bandas
    # espurias por interacción entre filtros)
    fw = np.linspace(F_DOWN + LC_BW, 600e6, 200001)
    peor = resp(fw, cual).max() - pk
    pn_int = N0_INT + 10 * np.log10(enbw)              # ruido en la interfaz
    return dict(
        il=-pk, fpk=fpk, bw3=bw3,
        caida=(rel(F_DOWN - 50e3), rel(F_DOWN + 50e3)),
        enbw=enbw, span=span,
        pn_out=pn_int + G_NETA,
        sn=P_DEBIL - pn_int,
        reparto=1 / (1 + 10 ** (-(P_DEBIL - pn_int) / 10)),
        subida_min=pn_int + MARGEN_DET - G_PREVIA,
        rechazos={k: rel(v) for k, v in ESPURIAS.items()},
        peor_alto=peor,
    )


# ---------------- Resumen ----------------
os.makedirs(CARPETA, exist_ok=True)
lineas = []


def out(s=""):
    print(s)
    lineas.append(s)


out("=== Plan de frecuencias ===")
out(f"Subida {F_UP/1e6:.3f} MHz | Bajada {F_DOWN/1e6:.3f} MHz | "
    f"OL {F_OL/1e6:.3f} MHz | BLS {(F_OL+F_UP)/1e6:.3f} MHz")
out()
out(f"=== Resonadores SAW: {N_RES} en serie ===")
out(f"L1 = {L1*1e6:.0f} uH, C1 = {C1*1e15:.4f} fF, R1 = {R1:.0f} ohm, "
    f"C0 = {C0*1e12:.1f} pF, Lp = {('-' if LP is None else f'{LP*1e9:.0f} nH')} "
    f"(Q = {Q_LP}, R serie = {2*np.pi*F_DOWN*(LP or 0)/Q_LP:.2f} ohm)")
out()
out(f"=== Pasabanda LC: Chebyshev 0,1 dB, orden {LC_ORDEN}, "
    f"BW {LC_BW/1e6:.0f} MHz (valores para uSimmics) ===")
out(f"Ce (entrada y salida, en serie): {CE*1e12:.3f} pF")
for k, c in enumerate(CRES, 1):
    out(f"Resonador {k}: L = {LC_L*1e9:.1f} nH en serie con {R_LC:.2f} ohm, "
        f"en paralelo con C = {c*1e12:.3f} pF (a masa)")
for k, c in enumerate(CC, 1):
    out(f"Acople {k}-{k+1} (en serie): {c*1e12:.3f} pF")
out()
out("=== Resultados (cálculo propio) ===")
for cual in CONFIGS:
    m = metricas(cual)
    out(f"--- {cual} ---")
    out(f"Pérdida {m['il']:.2f} dB en {m['fpk']/1e6:.4f} MHz | "
        f"BW -3 dB {m['bw3']/1e3:.0f} kHz | "
        f"caída ±50 kHz {m['caida'][0]:.1f} / {m['caida'][1]:.1f} dB")
    out(f"Ancho de banda de ruido (±{m['span']/1e6:.0f} MHz) "
        f"{m['enbw']/1e3:.0f} kHz | ruido a la salida {m['pn_out']:.1f} dBm "
        f"({10**(m['pn_out']/10):.0f} mW)")
    out(f"Señal más débil: S/N {m['sn']:.1f} dB, se lleva el "
        f"{100*m['reparto']:.0f} % de la potencia con ALC | "
        f"subida mínima detectable {m['subida_min']:.1f} dBm")
    out("Rechazo: " + " | ".join(f"{k}: {v:.1f} dB"
                                 for k, v in m["rechazos"].items())
        + f" | peor entre f0+{LC_BW/1e6:.0f} MHz y 600 MHz: "
          f"{m['peor_alto']:.1f} dB")
with open(os.path.join(CARPETA, "resumen.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")

# ---------------- Figuras ----------------
estilos = {"LC solo": "-", "SAW solos": "--",
           "LC + SAW directo": "-.", "LC + SAW aislados": ":"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
fz = np.linspace(F_DOWN - 1e6, F_DOWN + 1e6, 20001)
for cual in ["SAW solos", "LC + SAW directo", "LC + SAW aislados"]:
    ax[0].plot((fz - F_DOWN) / 1e3, resp(fz, cual), estilos[cual], label=cual)
ax[0].axvspan(-50, 50, alpha=0.15, label="Ventana de 100 kHz")
ax[0].set(xlabel=f"Desvío respecto de {F_DOWN/1e6:.2f} MHz [kHz]",
          ylabel="|S21| [dB]", ylim=(-50, 0), title="Banda de paso")
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=8)
fa = np.linspace(100e6, 800e6, 140001)
for cual in CONFIGS:
    ax[1].plot(fa / 1e6, resp(fa, cual), estilos[cual], label=cual)
for nombre, fx in ESPURIAS.items():
    ax[1].axvline(fx / 1e6, color="gray", lw=0.6)
ax[1].set(xlabel="Frecuencia [MHz]", ylim=(-140, 2), title="Banda ancha")
ax[1].grid(alpha=0.3)
ax[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CARPETA, "filtro_entrada.png"), dpi=150)
out()
out(f"Resumen y figura guardados en la carpeta '{CARPETA}/'")
