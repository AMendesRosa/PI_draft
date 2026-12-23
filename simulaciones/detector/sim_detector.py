# Simula el detector AD8307 y la lógica del microcontrolador con una señal de
# voz en SSB con pausas: piso de ruido autocalibrado, habilitación del PA por
# conteo de picos sobre el umbral (o por promedio), retención de 300 ms y control
# automático de nivel con el PE4312. Corre cuatro casos (solo ruido, señal débil,
# señal fuerte y barrido de nivel) y guarda en resultados/ el resumen y las figuras.
# Usa una voz sintética, o una grabación si se pasa un WAV:
#   python simulaciones/detector/sim_detector.py mi_voz.wav

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

# =====================================================================
# PARÁMETROS (cambiar acá)
# =====================================================================
CARPETA = "simulaciones/detector"
SEMILLA = 1
ARCHIVO_VOZ = sys.argv[1] if len(sys.argv) > 1 else None   # WAV con voz; None usa la voz sintética
ACTIVIDAD_DB = -35.0    # con voz grabada: nivel respecto del pico que cuenta como sílaba [dB]

# --- Señal en banda base compleja ---
FS = 400e3              # frecuencia de muestreo [Hz]
B_RUIDO = 150e3         # ancho de banda de ruido del filtro de entrada [Hz]
F_OFFSET = 10e3         # posición de la señal dentro de la ventana [Hz]

# --- Niveles en la entrada del AD8307 (Tabla de niveles del Cap. 9) ---
P_RUIDO = -59.7         # ruido sin señal [dBm]
P_DEBIL = -48.2         # PEP de la señal más débil [dBm]
P_FUERTE = -17.1        # PEP de la señal más fuerte [dBm]
OFFSET_SUBIDA = -61.8   # nivel de subida = nivel en el AD8307 + este valor [dB]

# --- AD8307 ---
PENDIENTE = 0.025       # [V/dB]
INTERCEPTO = -84.0      # [dBm]
R_SALIDA = 12.5e3       # resistencia de salida [ohm]
C_FILTRO = 1e-9         # capacitor externo en la salida [F]
C_INTERNA = 2.5e-12     # capacidad interna equivalente [F]

# --- ADC del microcontrolador ---
F_ADC = 10e3            # frecuencia de muestreo del ADC [Hz]
V_REF = 3.3             # referencia del ADC [V]
BITS = 12

# --- Lógica del microcontrolador ---
MODO = "picos"          # "picos": conteo de muestras sobre el umbral; "promedio": lectura promediada
UMBRAL_DB = 6.0         # umbral sobre el piso de ruido [dB]
VENTANA = 20e-3         # ventana del conteo de picos [s]
CONTEO_MIN = 10         # muestras sobre el umbral en la ventana para habilitar el PA
TAU_DET = 20e-3         # promedio de la lectura (piso de ruido y modo "promedio") [s]
T_APERTURA = {"picos": 5e-3, "promedio": 2e-3}   # tiempo con la condición cumplida para habilitar el PA [s]
T_CAL = 0.5             # calibración inicial del piso de ruido, sin señal [s]
TAU_PISO = 5.0          # seguimiento del piso de ruido con el PA apagado [s]
T_RETENCION = 0.5       # tiempo bajo el umbral para deshabilitar el PA [s]
LIBERACION = 6.0        # velocidad de liberación del detector de pico [dB/s]
PASO_ATEN = 0.5         # paso del PE4312 [dB]
ATEN_MAX = 31.5         # atenuación máxima del PE4312 [dB]
P_SALIDA = 30.0         # PEP objetivo a la salida [dBm]

# --- Casos ---
T_RUIDO = 60.0          # duración del caso de solo ruido [s]
T_VOZ = 20.0            # duración de los casos con voz [s]
T_BARRIDO = 20.0        # duración de cada punto del barrido [s]
NIVELES_BARRIDO = np.arange(-62.0, -37.0, 2.0)   # PEP en el AD8307 [dBm]
CONFIGS_BARRIDO = (("promedio", 6.0, 1e-3), ("promedio", 1.0, 20e-3), ("picos", 6.0, 20e-3))  # (modo, umbral [dB], TAU_DET [s])
# =====================================================================

SALIDA = os.path.join(CARPETA, "resultados", "voz_grabada" if ARCHIVO_VOZ else "")
DEC = int(round(FS / F_ADC))
rng = np.random.default_rng(SEMILLA)


def dbm_a_mw(p):
    return 10 ** (p / 10)


def filtro_ruido():
    """FIR pasabajos complejo cuyo ancho de banda de ruido es B_RUIDO."""
    fc = 0.5 * B_RUIDO
    for _ in range(20):
        h = signal.firwin(129, fc, fs=FS)
        _, H = signal.freqz(h, worN=8192, fs=FS, whole=True)
        enbw = np.sum(np.abs(H) ** 2) * FS / len(H) / np.abs(H[0]) ** 2
        fc *= B_RUIDO / enbw
    return h / np.sqrt(np.sum(h ** 2))


H_RUIDO = filtro_ruido()


def ruido(n, p_dbm):
    w = (rng.standard_normal(n + len(H_RUIDO)) + 1j * rng.standard_normal(n + len(H_RUIDO))) / np.sqrt(2)
    x = signal.lfilter(H_RUIDO, 1, w)[len(H_RUIDO):]
    return x * np.sqrt(dbm_a_mw(p_dbm) / np.mean(np.abs(x) ** 2))


def cargar_voz():
    """Lee el WAV y lo convierte en SSB (banda lateral superior) en banda base:
    filtro de 300 a 2700 Hz como el de un transmisor, señal analítica y
    remuestreo a FS. Devuelve la señal sin escalar y la máscara de sílabas."""
    from math import gcd
    from scipy.io import wavfile
    fs_a, a = wavfile.read(ARCHIVO_VOZ)
    a = a.astype(float)
    if a.ndim > 1:
        a = a.mean(axis=1)
    g = gcd(8000, int(fs_a))
    a = signal.resample_poly(a - a.mean(), 8000 // g, int(fs_a) // g)
    a = signal.sosfiltfilt(signal.butter(6, [300, 2700], "bandpass", fs=8000, output="sos"), a)
    z = signal.hilbert(a)
    p = np.convolve(np.abs(z) ** 2, np.ones(80) / 80, "same")
    act = 10 * np.log10(p / np.percentile(p, 99.5) + 1e-12) > ACTIVIDAD_DB
    z = signal.resample_poly(z, int(FS) // 8000, 1)
    act = np.repeat(act, int(FS) // 8000)[:len(z)]
    z *= np.exp(2j * np.pi * F_OFFSET * np.arange(len(z)) / FS)
    return z, act


def voz_grabada(duracion, pep_dbm):
    z, act = VOZ_GRABADA
    n = int(duracion * FS)
    i0 = int((T_CAL + 0.5) * FS)
    rep = int(np.ceil((n - i0) / len(z)))
    s = np.zeros(n, complex)
    activa = np.zeros(n, bool)
    s[i0:] = np.tile(z, rep)[:n - i0]
    activa[i0:] = np.tile(act, rep)[:n - i0]
    frase = activa.copy()
    huecos = int(0.35 * FS)
    bordes = np.flatnonzero(np.diff(activa.astype(int)))
    for f0, f1 in zip(bordes[1::2], bordes[2::2]):
        if f1 - f0 < huecos:
            frase[f0:f1 + 1] = True
    s *= np.sqrt(dbm_a_mw(pep_dbm) / np.max(np.abs(s) ** 2))
    return s, activa, frase


def voz(duracion, pep_dbm):
    if ARCHIVO_VOZ:
        return voz_grabada(duracion, pep_dbm)
    return voz_sintetica(duracion, pep_dbm)


def voz_sintetica(duracion, pep_dbm):
    """Voz sintética en SSB (banda lateral superior): frases de sílabas con
    tono y armónicos entre 300 y 2700 Hz, separadas por pausas. Devuelve la
    señal compleja y las máscaras de las sílabas y de las frases."""
    n = int(duracion * FS)
    s = np.zeros(n, complex)
    activa = np.zeros(n, bool)
    frase = np.zeros(n, bool)
    t = T_CAL + 0.5
    while t < duracion - 1:
        fin_frase = min(t + rng.uniform(1.5, 4.0), duracion - 0.5)
        ini_frase = t
        while t < fin_frase:
            d = rng.uniform(0.12, 0.30)
            i0, i1 = int(t * FS), min(int((t + d) * FS), n)
            tt = np.arange(i1 - i0) / FS
            f0 = rng.uniform(100, 220)
            k = np.arange(np.ceil(300 / f0), np.floor(2700 / f0) + 1)
            fk = k * f0
            a = 1 / (1 + ((fk - 700) / 400) ** 2) + 0.6 / (1 + ((fk - 1700) / 500) ** 2)
            fase = rng.uniform(0, 2 * np.pi, len(fk))
            x = np.exp(1j * (2 * np.pi * np.outer(tt, F_OFFSET + fk) + fase)) @ a
            env = np.sin(np.pi * tt / d) ** 0.5 * rng.uniform(0.5, 1.0)
            s[i0:i1] += x * env
            activa[i0:i1] = env > 0.1 * env.max()
            fin_silaba = i1
            t += d + (rng.uniform(0.15, 0.35) if rng.random() < 0.3 else rng.uniform(0.03, 0.12))
        frase[int(ini_frase * FS):fin_silaba] = True
        t = fin_frase + rng.uniform(0.4, 2.0)
    s *= np.sqrt(dbm_a_mw(pep_dbm) / np.max(np.abs(s) ** 2))
    return s, activa, frase


def detector(x):
    """Lectura del AD8307 muestreada por el ADC: potencia promediada por el
    polo de salida (R_SALIDA y C_FILTRO), escala logarítmica y cuantización."""
    tau = R_SALIDA * (C_FILTRO + C_INTERNA)
    a = np.exp(-1 / (FS * tau))
    p = signal.lfilter([1 - a], [1, -a], np.abs(x) ** 2)
    p_adc = p[::DEC]
    v = PENDIENTE * (10 * np.log10(np.maximum(p_adc, 1e-30)) - INTERCEPTO)
    lsb = V_REF / 2 ** BITS
    return np.clip(np.round(v / lsb) * lsb, 0, V_REF)


def micro(v, umbral_db=UMBRAL_DB, tau_det=None, modo=None):
    """Lógica del microcontrolador, muestra por muestra del ADC."""
    modo = modo or MODO
    dt = 1 / F_ADC
    n = len(v)
    w = int(round(VENTANA * F_ADC))
    sobre_umbral = np.zeros(n, bool)
    cuenta = 0
    a_det = np.exp(-dt / (tau_det or TAU_DET))
    vs_arr = signal.lfilter([1 - a_det], [1, -a_det], v, zi=[v[0] * a_det])[0]
    n_cal = int(T_CAL * F_ADC)
    piso = np.mean(vs_arr[n_cal // 2:n_cal])
    pa = np.zeros(n, bool)
    aten = np.zeros(n)
    pisos = np.zeros(n)
    on, sobre, bajo = False, 0.0, 0.0
    pico = v[0]
    v_min = PENDIENTE * (P_DEBIL - INTERCEPTO)
    caida = LIBERACION * PENDIENTE * dt
    for i in range(n):
        vs = vs_arr[i]
        umbral = piso + umbral_db * PENDIENTE
        if i >= n_cal:
            if modo == "picos":
                sobre_umbral[i] = v[i] > umbral
                cuenta += int(sobre_umbral[i]) - int(sobre_umbral[i - w])
                activo = cuenta >= CONTEO_MIN
            else:
                activo = vs > umbral
            sobre = sobre + dt if activo else 0.0
            bajo = 0.0 if activo else bajo + dt
            if not on and sobre >= T_APERTURA[modo]:
                on = True
            elif on and bajo >= T_RETENCION:
                on = False
            if not on and not activo:
                piso += (vs - piso) * dt / TAU_PISO
        pico = v[i] if v[i] > pico else max(pico - caida, piso)
        exceso = (pico - v_min) / PENDIENTE
        aten[i] = min(max(np.ceil(exceso / PASO_ATEN) * PASO_ATEN, 0.0), ATEN_MAX)
        pa[i] = on
        pisos[i] = piso
    return vs_arr, pisos, pa, aten


def salida(x, pa, aten):
    """Envolvente instantánea de la salida [dBm]; -inf con el PA deshabilitado."""
    g = P_SALIDA - P_DEBIL
    p = 10 * np.log10(np.maximum(np.abs(x) ** 2, 1e-30)) + g - np.repeat(aten, DEC)[:len(x)]
    p[~np.repeat(pa, DEC)[:len(x)]] = -np.inf
    return p


def bloques(p, t_blq=5e-3):
    blq = int(t_blq * FS)
    m = len(p) // blq
    return p[:m * blq].reshape(m, blq).max(1)


def metricas(pa, activa, frase):
    act = activa[::DEC][:len(pa)]
    fr = frase[::DEC][:len(pa)]
    cubierta = np.mean(pa[act]) if act.any() else np.nan
    inicios = np.flatnonzero(np.diff(act.astype(int)) == 1) + 1
    retardos, cortes = [], 0
    for i0 in inicios:
        if i0 > 0 and not pa[i0 - 1]:
            j = np.flatnonzero(pa[i0:i0 + int(0.5 * F_ADC)])
            if len(j):
                retardos.append(j[0] / F_ADC)
    cortes = int(np.sum(fr[np.flatnonzero(np.diff(pa.astype(int)) == -1)]))
    return cubierta, (np.median(retardos) if retardos else np.nan), cortes


def caso_voz(pep, duracion):
    s, activa, frase = voz(duracion, pep)
    x = s + ruido(len(s), P_RUIDO)
    v = detector(x)
    vs, piso, pa, aten = micro(v)
    out_s = salida(s, pa, aten)
    return dict(activa=activa, frase=frase, v=v, vs=vs, piso=piso, pa=pa, aten=aten,
                out=bloques(salida(x, pa, aten)), out_s=out_s)


os.makedirs(SALIDA, exist_ok=True)
lineas = []
if ARCHIVO_VOZ:
    VOZ_GRABADA = cargar_voz()
    s_ref, act_ref, _ = voz(T_VOZ, 0.0)
lineas.append(f"VOZ: {'grabada, ' + os.path.basename(ARCHIVO_VOZ) if ARCHIVO_VOZ else 'sintética'}")
if not ARCHIVO_VOZ:
    estado = rng.bit_generator.state
    s_ref, act_ref, _ = voz(T_VOZ, 0.0)
    rng.bit_generator.state = estado
p_ref = np.abs(s_ref) ** 2
lineas.append(f"  relación PEP / potencia media durante las sílabas: "
              f"{10 * np.log10(p_ref.max() / p_ref[act_ref].mean()):.1f} dB")
lineas.append("")

# --- Caso 1: solo ruido ---
v = detector(ruido(int(T_RUIDO * FS), P_RUIDO))
vs, piso, pa, _ = micro(v)
n_cal = int(T_CAL * F_ADC)
activaciones = int(np.sum(np.diff(pa.astype(int)) == 1))
w = int(round(VENTANA * F_ADC))
p_pico = np.mean(v[n_cal:] > piso[-1] + UMBRAL_DB * PENDIENTE)
conteo = np.convolve(v[n_cal:] > piso[-1] + UMBRAL_DB * PENDIENTE, np.ones(w), "valid")
lam = w * p_pico
k = np.arange(CONTEO_MIN)
cola = 1 - np.sum(np.exp(-lam) * lam ** k / np.array([np.prod(np.arange(1, j + 1)) for j in k]))
lineas += [
    f"MODO: {MODO}, umbral {UMBRAL_DB:g} dB sobre el piso" +
    (f", {CONTEO_MIN} muestras sobre el umbral en {VENTANA * 1e3:g} ms" if MODO == "picos" else
     f", promedio de {TAU_DET * 1e3:g} ms"),
    "",
    "SOLO RUIDO",
    f"  duración simulada: {T_RUIDO:.0f} s",
    f"  lectura media del ruido: {np.mean(v[n_cal:]):.3f} V; piso calibrado: {piso[-1]:.3f} V; "
    f"umbral: {piso[-1] + UMBRAL_DB * PENDIENTE:.3f} V",
    f"  desvío de la lectura promediada (TAU_DET = {TAU_DET * 1e3:.0f} ms): "
    f"{np.std(vs[n_cal:]) / PENDIENTE:.2f} dB",
    f"  muestras del ruido sobre el umbral: {100 * p_pico:.3f} %; conteo máximo en {VENTANA * 1e3:g} ms: "
    f"{conteo.max():.0f} (se habilita con {CONTEO_MIN})",
    f"  activaciones falsas del PA: {activaciones}; estimadas con Poisson (modo picos): "
    f"{cola * 3600 / VENTANA:.2g} por hora",
    "",
]

# --- Casos 2 y 3: señal débil y fuerte ---
casos = {}
for nombre, pep in (("débil", P_DEBIL), ("fuerte", P_FUERTE)):
    c = caso_voz(pep, T_VOZ)
    casos[nombre] = c
    cub, ret, cortes = metricas(c["pa"], c["activa"], c["frase"])
    fin = np.isfinite(c["out"])
    on = np.isfinite(c["out_s"])
    lineas += [
        f"SEÑAL {nombre.upper()} (PEP {pep:.1f} dBm en el AD8307, {pep + OFFSET_SUBIDA:.1f} dBm de subida)",
        f"  sílabas retransmitidas: {100 * cub:.1f} %",
        f"  retardo mediano de apertura: {1e3 * ret:.1f} ms",
        f"  cierres del PA en medio de una frase: {cortes}",
        f"  atenuación del PE4312 con voz: {np.max(c['aten'][c['pa']]) if c['pa'].any() else 0:.1f} dB máx.",
        f"  envolvente de la señal a la salida: máx. {np.max(c['out_s'][on]):.2f} dBm; tiempo por encima de "
        f"{P_SALIDA + 0.5:.1f} dBm: {100 * np.mean(c['out_s'][on] > P_SALIDA + 0.5):.3f} % del tiempo con el PA habilitado",
        f"  envolvente de señal más ruido a la salida: máx. {np.max(c['out'][fin]):.2f} dBm",
        "",
    ]

# --- Caso 4: barrido de nivel ---
def etiqueta(cfg):
    if cfg[0] == "picos":
        return f"picos {cfg[1]:g} dB, {CONTEO_MIN} en {VENTANA * 1e3:g} ms"
    return f"promedio {cfg[1]:g} dB, {cfg[2] * 1e3:g} ms"


cobertura = {c: [] for c in CONFIGS_BARRIDO}
retardo = {c: [] for c in CONFIGS_BARRIDO}
falsas = {}
for pep in NIVELES_BARRIDO:
    s, activa, frase = voz(T_BARRIDO, pep)
    v = detector(s + ruido(len(s), P_RUIDO))
    for cfg in CONFIGS_BARRIDO:
        _, _, pa, _ = micro(v, cfg[1], cfg[2], cfg[0])
        cub, ret, _ = metricas(pa, activa, frase)
        cobertura[cfg].append(100 * cub)
        retardo[cfg].append(1e3 * ret)
v = detector(ruido(int(T_RUIDO * FS), P_RUIDO))
for cfg in CONFIGS_BARRIDO:
    _, _, pa, _ = micro(v, cfg[1], cfg[2], cfg[0])
    falsas[cfg] = int(np.sum(np.diff(pa.astype(int)) == 1))
lineas.append("BARRIDO (sílabas retransmitidas [%] / retardo mediano de apertura [ms])")
lineas.append("  PEP AD8307 [dBm]  subida [dBm]  " + "  ".join(f"{etiqueta(c):>28}" for c in CONFIGS_BARRIDO))
for i, pep in enumerate(NIVELES_BARRIDO):
    lineas.append(f"  {pep:16.1f}  {pep + OFFSET_SUBIDA:12.1f}  " +
                  "  ".join(f"{cobertura[c][i]:21.1f} / {retardo[c][i]:4.0f}" for c in CONFIGS_BARRIDO))
lineas.append(f"  activaciones falsas en {T_RUIDO:.0f} s de ruido: " +
              ", ".join(f"{etiqueta(c)}: {falsas[c]}" for c in CONFIGS_BARRIDO))

with open(os.path.join(SALIDA, "resumen.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")
print("\n".join(lineas))

# --- Figura de los casos con voz ---
colores = {"lectura": "#185FA5", "piso": "#888780", "umbral": "#E24B4A",
           "pa": "#1D9E75", "voz": "#EF9F27", "aten": "#7F77DD", "out": "#D4537E"}
fig, ax = plt.subplots(4, 2, figsize=(13, 9), sharex="col")
for j, (nombre, c) in enumerate(casos.items()):
    t = np.arange(len(c["v"])) / F_ADC
    ax[0, j].plot(t, c["v"], color=colores["lectura"], lw=0.3, alpha=0.35, label="Lectura del ADC")
    ax[0, j].plot(t, c["vs"], color=colores["lectura"], lw=0.8, label=f"Promedio de {TAU_DET * 1e3:g} ms")
    ax[0, j].plot(t, c["piso"], color=colores["piso"], lw=1.2, label="Piso de ruido")
    ax[0, j].plot(t, c["piso"] + UMBRAL_DB * PENDIENTE, color=colores["umbral"], lw=1.2, ls="--", label="Umbral")
    ax[0, j].set_ylabel("Tensión [V]")
    ax[0, j].set_title(f"Señal {nombre}: PEP {P_DEBIL if nombre == 'débil' else P_FUERTE:.1f} dBm en el AD8307")
    act = c["activa"][::DEC][:len(t)]
    ax[1, j].fill_between(t, 0, act, color=colores["voz"], alpha=0.5, step="post", label="Sílabas")
    ax[1, j].plot(t, 0.5 * c["pa"] + 0.25, color=colores["pa"], lw=1.4, label="PA habilitado")
    ax[1, j].set_yticks([])
    ax[2, j].plot(t, c["aten"], color=colores["aten"], lw=1.0)
    ax[2, j].set_ylabel("Atenuación [dB]")
    to = np.arange(len(c["out"])) * 5e-3
    ax[3, j].plot(to, c["out"], color=colores["out"], lw=0.7, label="Pico de la salida cada 5 ms")
    ax[3, j].axhline(P_SALIDA, color=colores["umbral"], lw=1.0, ls="--", label=f"{P_SALIDA:.0f} dBm")
    ax[3, j].set_ylim(P_SALIDA - 35, P_SALIDA + 5)
    ax[3, j].set_ylabel("Salida [dBm]")
    ax[3, j].set_xlabel("Tiempo [s]")
    for a in ax[:, j]:
        a.grid(alpha=0.3)
ax[0, 0].legend(loc="upper right", fontsize=8)
ax[1, 0].legend(loc="upper right", fontsize=8)
ax[3, 0].legend(loc="lower right", fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(SALIDA, "detector_casos.png"), dpi=150)

# --- Figura del barrido ---
fig, ax = plt.subplots(figsize=(7, 4.2))
nombres = {"promedio": "Promedio de {t:g} ms, umbral de {u:g} dB",
           "picos": "Picos: umbral de {u:g} dB, " + f"{CONTEO_MIN} muestras en {VENTANA * 1e3:g} ms"}
for cfg, col in zip(CONFIGS_BARRIDO, ("#888780", "#185FA5", "#1D9E75")):
    ax.plot(NIVELES_BARRIDO, cobertura[cfg], "o-", color=col,
            label=nombres[cfg[0]].format(t=cfg[2] * 1e3, u=cfg[1]))
ax.axvline(P_DEBIL, color="#E24B4A", ls="--", lw=1.0, label="Señal más débil especificada")
ax.set_xlabel("PEP en el AD8307 [dBm]")
ax.set_ylabel("Sílabas retransmitidas [%]")
sec = ax.secondary_xaxis("top", functions=(lambda x: x + OFFSET_SUBIDA, lambda x: x - OFFSET_SUBIDA))
sec.set_xlabel("Nivel de subida [dBm]")
ax.set_ylim(0, 102)
ax.grid(alpha=0.3)
ax.legend(fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig(os.path.join(SALIDA, "detector_barrido.png"), dpi=150)
