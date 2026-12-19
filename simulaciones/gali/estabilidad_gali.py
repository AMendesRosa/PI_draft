# Estabilidad y ganancia del GALI-1+ a partir de sus parámetros S medidos para
# 32, 40 y 48 mA y -45, 25 y 85 °C: calcula K, |Δ| y μ en todo el rango de los
# archivos, ordena las condiciones por su μ mínimo y guarda en resultados/ el
# resumen y la figura de μ y de la ganancia en función de la frecuencia.

import glob
import os
import re

import matplotlib.pyplot as plt
import numpy as np

# =====================================================================
# PARÁMETROS (cambiar acá)
# =====================================================================
CARPETA = "simulaciones/gali"
F_DISENO = 435.72e6     # frecuencia de trabajo [Hz]
# =====================================================================

SALIDA = os.path.join(CARPETA, "resultados")


def leer_s2p(ruta):
    """Devuelve frecuencias [Hz], S11, S21, S12, S22 (complejos) y la
    corriente y temperatura indicadas en el encabezado."""
    unidad, formato = 1e6, "DB"
    corriente = temperatura = None
    filas = []
    with open(ruta, encoding="latin-1") as fh:
        for linea in fh:
            s = linea.strip()
            if not s:
                continue
            if s.startswith("!"):
                m = re.search(r"Icc\s*=\s*(\d+)\s*mA", s)
                if m:
                    corriente = int(m.group(1))
                m = re.search(r"Temperature\s*=\s*([+-]?\d+)", s)
                if m:
                    temperatura = int(m.group(1))
                continue
            if s.startswith("#"):
                t = s[1:].upper().split()
                unidad = {"HZ": 1, "KHZ": 1e3, "MHZ": 1e6, "GHZ": 1e9}[t[0]]
                formato = t[2]
                continue
            filas.append([float(x) for x in s.split()[:9]])
    a = np.array(filas)
    f = a[:, 0] * unidad
    S = []
    for k in range(4):
        x, y = a[:, 1 + 2 * k], a[:, 2 + 2 * k]
        if formato == "DB":
            S.append(10 ** (x / 20) * np.exp(1j * np.radians(y)))
        elif formato == "MA":
            S.append(x * np.exp(1j * np.radians(y)))
        else:
            S.append(x + 1j * y)
    return f, S, corriente, temperatura


def estabilidad(s11, s21, s12, s22):
    delta = s11 * s22 - s12 * s21
    k = (1 - abs(s11) ** 2 - abs(s22) ** 2 + abs(delta) ** 2) / (2 * abs(s12 * s21))
    mu = (1 - abs(s11) ** 2) / (abs(s22 - delta * np.conj(s11)) + abs(s12 * s21))
    return k, abs(delta), mu


archivos = sorted(glob.glob(os.path.join(CARPETA, "*.[sS]2[pP]")))
if not archivos:
    raise SystemExit(f"No hay archivos .s2p en '{CARPETA}/'")

casos = []
for ruta in archivos:
    f, (s11, s21, s12, s22), i_cc, temp = leer_s2p(ruta)
    k, delta, mu = estabilidad(s11, s21, s12, s22)
    g = 20 * np.log10(abs(s21))
    casos.append(dict(
        archivo=os.path.basename(ruta), i=i_cc, t=temp, f=f, k=k, delta=delta,
        mu=mu, g=g, mu_min=mu.min(), f_mu_min=f[mu.argmin()],
        k_min=k.min(), delta_max=delta.max(),
        g_diseno=np.interp(F_DISENO, f, g),
    ))
casos.sort(key=lambda c: c["mu_min"])

# ---------------- Resumen ----------------
os.makedirs(SALIDA, exist_ok=True)
lineas = []


def out(s=""):
    print(s)
    lineas.append(s)


f_lim = casos[0]["f"]
out(f"=== Estabilidad del GALI-1+ ({f_lim.min()/1e6:.0f} MHz a "
    f"{f_lim.max()/1e9:.1f} GHz), ordenado por μ mínimo ===")
out(f"{'Condición':<16}{'μ mín':>8}{'en':>11}{'K mín':>8}{'|Δ| máx':>9}"
    f"{'G en ' + f'{F_DISENO/1e6:.2f} MHz':>19}")
for c in casos:
    cond = f"{c['i']} mA, {c['t']:+d} °C"
    out(f"{cond:<16}{c['mu_min']:>8.2f}{c['f_mu_min']/1e6:>8.0f} MHz"
        f"{c['k_min']:>8.2f}{c['delta_max']:>9.2f}{c['g_diseno']:>15.2f} dB")
estable = all(c["mu_min"] > 1 for c in casos)
out()
out("Incondicionalmente estable en todas las condiciones (μ > 1): "
    + ("sí" if estable else "NO"))
g = [c["g_diseno"] for c in casos]
out(f"Ganancia en {F_DISENO/1e6:.2f} MHz: de {min(g):.2f} a {max(g):.2f} dB")
with open(os.path.join(SALIDA, "resumen.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")

# ---------------- Figura ----------------
colores = {-45: "tab:blue", 25: "tab:green", 85: "tab:red"}
estilos = {32: ":", 40: "-", 48: "--"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
for c in sorted(casos, key=lambda c: (c["t"], c["i"])):
    kw = dict(color=colores.get(c["t"], "k"), ls=estilos.get(c["i"], "-"),
              label=f"{c['i']} mA, {c['t']:+d} °C")
    ax[0].semilogx(c["f"] / 1e6, c["mu"], **kw)
    ax[1].semilogx(c["f"] / 1e6, c["g"], **kw)
ax[0].axhline(1, color="k", lw=0.8)
ax[0].set(xlabel="Frecuencia [MHz]", ylabel="μ", ylim=(0, None),
          title="Factor de estabilidad μ")
ax[1].axvline(F_DISENO / 1e6, color="gray", lw=0.8)
ax[1].set(xlabel="Frecuencia [MHz]", ylabel="|S21| [dB]",
          title="Ganancia")
for a in ax:
    a.grid(alpha=0.3, which="both")
ax[0].legend(fontsize=8, ncol=3, loc="lower right")
plt.tight_layout()
plt.savefig(os.path.join(SALIDA, "gali_estabilidad.png"), dpi=150)
out()
out(f"Resumen y figura guardados en la carpeta '{SALIDA}/'")
