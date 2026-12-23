# Visualizador interactivo de la órbita de un satélite LEO, su huella y los pases sobre Argentina.
# Inclinación (0 a 180°), altura (400 a 800 km) y elevación mínima (0 a 20°), con tablero de datos.
# Requiere numpy, pyvista, pyvistaqt y PyQt5: pip install numpy pyvista pyvistaqt PyQt5
# Ejecutar desde la raíz del repo con: python simulaciones/orbitas/orbitas_pases.py

import sys

try:
    import numpy as np
    import pyvista as pv
    from pyvistaqt import QtInteractor
    from PyQt5 import QtCore, QtWidgets
except ImportError as error:
    sys.exit(f"Falta un paquete ({error.name}). Instalalos con:\n"
                          f"    pip install numpy pyvista pyvistaqt PyQt5")

MU = 3.986004418e14
RE = 6378137.0
J2 = 1.08263e-3
WE = 7.2921159e-5
RAAN0 = np.radians(110)
DT_MS = 30

CORDOBA = (-31.4, -64.2)
ESTACIONES_ARG = {
    "La Quiaca": (-22.1, -65.6), "Córdoba": CORDOBA, "Buenos Aires": (-34.6, -58.4),
    "Bariloche": (-41.1, -71.3), "Ushuaia": (-54.8, -68.3),
}
ESTACIONES_CONO_SUR = {
    "Antofagasta": (-23.6, -70.4), "Santiago": (-33.4, -70.7), "Punta Arenas": (-53.2, -70.9),
    "Asunción": (-25.3, -57.6), "Montevideo": (-34.9, -56.2), "Porto Alegre": (-30.0, -51.2),
}
ESTACIONES_SUDAMERICA = {
    "La Paz": (-16.5, -68.1), "Lima": (-12.0, -77.0), "Quito": (-0.2, -78.5), "Bogotá": (4.7, -74.1),
    "Caracas": (10.5, -66.9), "Manaos": (-3.1, -60.0), "Brasilia": (-15.8, -47.9), "Recife": (-8.0, -34.9),
    "San Pablo": (-23.5, -46.6),
}
REGIONES = {
    "Argentina": ESTACIONES_ARG,
    "Cono Sur": {**ESTACIONES_ARG, **ESTACIONES_CONO_SUR},
    "Sudamérica": {**ESTACIONES_ARG, **ESTACIONES_CONO_SUR, **ESTACIONES_SUDAMERICA},
}
DESCRIPCION = {
    "Argentina": "De La Quiaca a Ushuaia.",
    "Cono Sur": "Argentina más Chile, Uruguay, Paraguay y el sur de Brasil.",
    "Sudamérica": "Todo el continente, de Caracas a Ushuaia.",
}
TODAS = REGIONES["Sudamérica"]
ALTURA_KM = {
    "La Quiaca": 3.44, "Córdoba": 0.40, "Buenos Aires": 0.03, "Bariloche": 0.89, "Ushuaia": 0.02,
    "Antofagasta": 0.04, "Santiago": 0.57, "Punta Arenas": 0.03, "Asunción": 0.04, "Montevideo": 0.04,
    "Porto Alegre": 0.01, "La Paz": 3.64, "Lima": 0.15, "Quito": 2.85, "Bogotá": 2.64, "Caracas": 0.90,
    "Manaos": 0.09, "Brasilia": 1.17, "Recife": 0.01, "San Pablo": 0.76,
}
SUDAMERICA = [(12.4, -71.7), (10.5, -66), (10.7, -61.9), (8.6, -60), (6.8, -58), (5.8, -55), (5, -52), (4, -51.1),
              (1.5, -50), (-1, -48.5), (-2.5, -44.3), (-3, -40), (-5, -36), (-8, -34.9), (-13, -38.5), (-18, -39.5),
              (-23, -42), (-24, -46.5), (-28.5, -48.8), (-32, -52.1), (-34.9, -56.2), (-36.4, -56.7),
              (-38.2, -57.7), (-38.8, -62.3), (-41, -65), (-45, -65.3), (-47.8, -65.9), (-50.1, -68.1),
              (-52.3, -68.4), (-55, -67), (-55.5, -69), (-53, -74), (-47, -75), (-42, -73.8), (-37, -73.5),
              (-33, -71.7), (-27, -70.9), (-18.5, -70.3), (-15, -75.5), (-12, -77.1), (-6, -81), (-3.5, -80.4),
              (-1, -80.5), (1.5, -79), (4, -77.3), (7.5, -77.8), (9, -79.5), (8.3, -77), (9.5, -76),
              (11, -74.8), (12.4, -71.7)]
ARGENTINA = [(-22.1, -65.7), (-22.2, -62.3), (-25.3, -57.6), (-26.2, -53.7), (-28, -55.6), (-30.2, -57.6),
             (-33, -58.4), (-34.4, -57.5), (-36.4, -56.7), (-38.2, -57.7), (-38.8, -62.3), (-40.6, -62.1),
             (-41, -65), (-42.6, -63.8), (-45, -65.3), (-46.4, -67.6), (-47.8, -65.9), (-50.1, -68.1),
             (-52.3, -68.4), (-52, -71.9), (-50, -71.4), (-49.3, -73.5), (-47, -72.3), (-44, -71.7),
             (-40, -71.9), (-36.6, -71.1), (-33, -70), (-29.5, -70.2), (-27, -68.8), (-24, -68.4),
             (-22.4, -66.9), (-22.1, -65.7)]
TIERRA_DEL_FUEGO = [(-52.6, -68.6), (-53.4, -68.2), (-54.9, -67.3), (-54.9, -68.6), (-52.6, -68.6)]

FONDO = "#0E1116"
C_TIERRA, C_GRILLA, C_ARG, C_CONT = "#185FA5", "#85B7EB", "#EF9F27", "#B3B3B3"
C_ORBITA, C_SAT, C_HUELLA = "#7F77DD", "#D4537E", "#1D9E75"
C_CBA, C_OTRAS, C_VE, C_TRAZA = "#E24B4A", "#F2F2F2", "#97C459", "#ED93B1"

ESTILO = """
QWidget { background: #0E1116; color: #E6E6E6; font-size: 11px; }
QLabel#titulo { font-size: 14px; font-weight: 600; }
QLabel#sub { color: #9AA3AD; font-size: 10px; }
QLabel#seccion { color: #9AA3AD; font-size: 10px; letter-spacing: 1px; margin-top: 4px; }
QFrame#tarjeta { background: #171B22; border: 1px solid #262C36; border-radius: 10px; }
QFrame#destacada { background: #171B22; border: 2px solid #1D9E75; border-radius: 10px; }
QFrame#tarjeta QLabel, QFrame#destacada QLabel { background: transparent; }
QLabel#clave { color: #9AA3AD; background: transparent; }
QLabel#valor { font-weight: 600; background: transparent; }
QLabel#grande { font-size: 18px; font-weight: 600; color: #5DCAA5; background: transparent; }
QLabel#tipo { border-radius: 9px; padding: 2px 10px; font-weight: 600; }
QPushButton { background: #1E242D; border: 1px solid #323A46; border-radius: 7px; padding: 4px 8px; }
QPushButton:hover { background: #262E39; }
QPushButton:checked { background: #13392F; border-color: #1D9E75; color: #9FE1CB; }
QSlider::groove:horizontal { height: 6px; background: #262C36; border-radius: 3px; }
QSlider::sub-page:horizontal { background: #1D9E75; border-radius: 3px; }
QSlider::handle:horizontal { background: #E6E6E6; width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; }
QSlider::handle:horizontal:hover { background: #9FE1CB; }
QDoubleSpinBox { background: #171B22; border: 1px solid #323A46; border-radius: 6px; padding: 3px 6px; min-width: 60px; }
QDoubleSpinBox:focus { border-color: #1D9E75; }
QComboBox { background: #171B22; border: 1px solid #323A46; border-radius: 6px; padding: 3px 6px; }
QComboBox QAbstractItemView { background: #171B22; selection-background-color: #13392F; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #323A46; background: #171B22; }
QCheckBox::indicator:checked { background: #1D9E75; border-color: #1D9E75; }
"""


def ll2xyz(lat, lon, r=1.0):
    la, lo = np.radians(lat), np.radians(lon)
    return np.array([r * np.cos(la) * np.cos(lo), r * np.cos(la) * np.sin(lo), r * np.sin(la)])


def eci(u, inc, raan, r):
    return np.array([r * (np.cos(raan) * np.cos(u) - np.sin(raan) * np.sin(u) * np.cos(inc)),
                     r * (np.sin(raan) * np.cos(u) + np.cos(raan) * np.sin(u) * np.cos(inc)),
                     r * np.sin(u) * np.sin(inc)])


def rot_z(v, ang):
    c, s = np.cos(ang), np.sin(ang)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]])


def refraccion(h_km, elev_deg):
    """Corrección de refracción troposférica en grados (ITU-R P.834, ec. 9)."""
    th, hs = elev_deg, min(h_km, 3.0)
    return 1 / (1.314 + 0.6437 * th + 0.02869 * th ** 2
                + hs * (0.2305 + 0.09428 * th + 0.01096 * th ** 2) + 0.008583 * hs ** 2)


def mascara_real(mask_deg, h_km, refr):
    return mask_deg - refraccion(h_km, mask_deg) if refr else mask_deg


def radio_huella(h, mask_deg, refr=False):
    e = np.radians(mascara_real(mask_deg, 0.0, refr))
    return np.arccos(RE * np.cos(e) / (RE + h)) - e


def estadisticas(h, inc_deg, mask_deg, sitios, refr=False, dias=3, dt=20.0):
    a = RE + h
    n = np.sqrt(MU / a ** 3)
    i = np.radians(inc_deg)
    raan_dot = -1.5 * n * J2 * (RE / a) ** 2 * np.cos(i)
    t = np.arange(0, dias * 86400, dt)
    x, y, z = eci(n * t, i, 0.3 + raan_dot * t, a)
    th = WE * t
    S = np.stack([np.cos(th) * x + np.sin(th) * y, -np.sin(th) * x + np.cos(th) * y, z], 1)
    vis_union = np.zeros(len(t), bool)
    vis_cba = None
    for nombre, (la, lo) in sitios.items():
        g = ll2xyz(la, lo, RE)
        r = S - g
        smask = np.sin(np.radians(mascara_real(mask_deg, ALTURA_KM.get(nombre, 0.0), refr)))
        v = (r @ g) / (np.linalg.norm(r, axis=1) * RE) >= smask
        vis_union |= v
        if nombre == "Córdoba":
            vis_cba = v

    def pases(v):
        d = np.diff(v.astype(int))
        ini, fin = np.where(d == 1)[0], np.where(d == -1)[0]
        if len(fin) and len(ini) and fin[0] < ini[0]:
            fin = fin[1:]
        m = min(len(ini), len(fin))
        dur = (fin[:m] - ini[:m]) * dt / 60
        return len(dur) / dias, (dur.max() if m else 0.0), v.sum() * dt / 60 / dias

    T = 2 * np.pi * np.sqrt(a ** 3 / MU)
    lam = radio_huella(h, mask_deg, refr)
    return {"vel": np.sqrt(MU / a) / 1000, "periodo": T / 60, "huella": lam * 6371,
            "pase_max": 2 * lam / (2 * np.pi) * T / 60, "cba": pases(vis_cba), "arg": pases(vis_union)}


def polilinea(pts):
    pts = np.asarray(pts, float)
    linea = pv.PolyData(pts)
    linea.lines = np.hstack([[len(pts)], np.arange(len(pts))])
    return linea


def num(x, d=0):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


class Control(QtWidgets.QWidget):
    cambio = QtCore.pyqtSignal(float)

    def __init__(self, nombre, minimo, maximo, paso, valor, unidad, decimales):
        super().__init__()
        self.escala = 1 / paso
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 2)
        lay.setSpacing(2)
        fila = QtWidgets.QHBoxLayout()
        etiqueta = QtWidgets.QLabel(nombre)
        self.caja = QtWidgets.QDoubleSpinBox()
        self.caja.setRange(minimo, maximo)
        self.caja.setSingleStep(paso)
        self.caja.setDecimals(decimales)
        self.caja.setSuffix(f" {unidad}")
        self.caja.setValue(valor)
        self.caja.setKeyboardTracking(False)
        self.caja.setLocale(QtCore.QLocale(QtCore.QLocale.Spanish, QtCore.QLocale.Argentina))
        self.caja.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.caja.setAlignment(QtCore.Qt.AlignRight)
        fila.addWidget(etiqueta)
        fila.addStretch()
        fila.addWidget(self.caja)
        self.barra = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.barra.setRange(round(minimo * self.escala), round(maximo * self.escala))
        self.barra.setValue(round(valor * self.escala))
        lay.addLayout(fila)
        lay.addWidget(self.barra)
        self.barra.valueChanged.connect(self._de_barra)
        self.caja.valueChanged.connect(self._de_caja)

    def _de_barra(self, v):
        self.caja.blockSignals(True)
        self.caja.setValue(v / self.escala)
        self.caja.blockSignals(False)
        self.cambio.emit(v / self.escala)

    def _de_caja(self, v):
        self.barra.blockSignals(True)
        self.barra.setValue(round(v * self.escala))
        self.barra.blockSignals(False)
        self.cambio.emit(v)

    def poner(self, v):
        self.caja.setValue(v)

    def valor(self):
        return self.caja.value()


def tarjeta(nombre_objeto="tarjeta"):
    f = QtWidgets.QFrame()
    f.setObjectName(nombre_objeto)
    g = QtWidgets.QGridLayout(f)
    g.setContentsMargins(10, 8, 10, 8)
    g.setHorizontalSpacing(10)
    g.setVerticalSpacing(2)
    return f, g


class Ventana(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Órbitas LEO y pases sobre Argentina")
        self.t = 0.0
        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        raiz = QtWidgets.QHBoxLayout(central)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)

        izq = QtWidgets.QWidget()
        col_izq = QtWidgets.QVBoxLayout(izq)
        col_izq.setContentsMargins(0, 0, 0, 6)
        col_izq.setSpacing(4)
        self.pl = QtInteractor(izq)
        col_izq.addWidget(self.pl.interactor, stretch=1)
        punto = "<span style='color:{}; font-size:14px'>●</span> {}"
        leyenda = QtWidgets.QLabel("&nbsp;&nbsp;&nbsp;".join(punto.format(c, t) for c, t in (
            (C_ORBITA, "Órbita"), (C_SAT, "Satélite"), (C_HUELLA, "Huella"), (C_TRAZA, "Zona cubierta"),
            (C_ARG, "Argentina"), (C_CBA, "Córdoba"), (C_OTRAS, "Otras estaciones"),
            (C_VE, "Estación que ve el satélite"))))
        leyenda.setObjectName("sub")
        leyenda.setAlignment(QtCore.Qt.AlignCenter)
        leyenda.setWordWrap(True)
        col_izq.addWidget(leyenda)
        raiz.addWidget(izq, stretch=1)

        panel = QtWidgets.QWidget()
        panel.setFixedWidth(272)
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        scroll.setWidget(panel)
        scroll.setFixedWidth(288)
        raiz.addWidget(scroll)
        col = QtWidgets.QVBoxLayout(panel)
        col.setContentsMargins(10, 10, 10, 10)
        col.setSpacing(4)

        titulo = QtWidgets.QLabel("Pases de un satélite LEO")
        titulo.setObjectName("titulo")
        titulo.setWordWrap(True)
        sub = QtWidgets.QLabel("Arrastrá el globo para girarlo y usá la rueda para el zoom.")
        sub.setObjectName("sub")
        sub.setWordWrap(True)
        col.addWidget(titulo)
        col.addWidget(sub)

        col.addWidget(self._seccion("REGIÓN"))
        self.cmb_region = QtWidgets.QComboBox()
        self.cmb_region.addItems(list(REGIONES))
        self.cmb_region.currentIndexChanged.connect(self._cambiar_region)
        col.addWidget(self.cmb_region)
        self.lbl_region = QtWidgets.QLabel()
        self.lbl_region.setObjectName("sub")
        self.lbl_region.setWordWrap(True)
        col.addWidget(self.lbl_region)

        col.addWidget(self._seccion("TIPOS DE ÓRBITA"))
        fila = QtWidgets.QHBoxLayout()
        self.presets = []
        for texto, valor in (("Ecuatorial\n0°", 0.0), ("Tipo ISS\n51,6°", 51.6), ("Heliosincrónica\n97,4°", 97.4)):
            b = QtWidgets.QPushButton(texto)
            b.setCheckable(True)
            b.clicked.connect(lambda _, v=valor: self.c_inc.poner(v))
            fila.addWidget(b)
            self.presets.append((b, valor))
        col.addLayout(fila)

        col.addWidget(self._seccion("PARÁMETROS"))
        self.c_inc = Control("Inclinación", 0, 180, 0.1, 97.4, "°", 1)
        self.c_alt = Control("Altura", 400, 800, 10, 500, "km", 0)
        self.c_msk = Control("Elevación mínima", 0, 20, 1, 0, "°", 0)
        self.c_vel = Control("Velocidad de la animación", 100, 3000, 50, 900, "×", 0)
        for c in (self.c_inc, self.c_alt, self.c_msk, self.c_vel):
            col.addWidget(c)
        for c in (self.c_inc, self.c_alt, self.c_msk):
            c.cambio.connect(self._programar_calculo)

        fila = QtWidgets.QHBoxLayout()
        self.chk_run = QtWidgets.QCheckBox("Reproducir")
        self.chk_run.setChecked(True)
        self.chk_seg = QtWidgets.QCheckBox("Vista desde Argentina")
        self.chk_seg.setChecked(True)
        fila.addWidget(self.chk_run)
        fila.addWidget(self.chk_seg)
        col.addLayout(fila)
        fila = QtWidgets.QHBoxLayout()
        self.chk_refr = QtWidgets.QCheckBox("Refracción atmosférica (ITU-R P.834)")
        self.chk_refr.setChecked(True)
        self.chk_refr.toggled.connect(self._programar_calculo)
        col.addWidget(self.chk_refr)
        self.chk_traza = QtWidgets.QCheckBox("Traza de la huella")
        self.chk_traza.setChecked(True)
        b_centrar = QtWidgets.QPushButton("Centrar en Argentina")
        b_centrar.clicked.connect(self.centrar)
        fila.addWidget(self.chk_traza)
        fila.addWidget(b_centrar)
        col.addLayout(fila)
        self.chk_seg.toggled.connect(lambda on: on and self.centrar())

        col.addWidget(self._seccion("AHORA"))
        f, g = tarjeta()
        self.v_ahora = self._filas(g, 0, ["Tiempo simulado", "La región ve el satélite", "Estaciones que lo ven"])
        self.v_ahora[2].setWordWrap(True)
        col.addWidget(f)

        self.lbl_sec_region = self._seccion("")
        col.addWidget(self.lbl_sec_region)
        f, g = tarjeta("destacada")
        self.lbl_total = QtWidgets.QLabel()
        self.lbl_total.setObjectName("grande")
        g.addWidget(self.lbl_total, 0, 0, 1, 2)
        self.v_arg = self._filas(g, 1, ["Pases por día", "Pase más largo", "Total por día"])
        col.addWidget(f)

        col.addWidget(self._seccion("CÓRDOBA"))
        f, g = tarjeta()
        self.v_cba = self._filas(g, 0, ["Pases por día", "Pase más largo", "Total por día"])
        col.addWidget(f)

        col.addWidget(self._seccion("ÓRBITA"))
        f, g = tarjeta()
        self.lbl_tipo = QtWidgets.QLabel()
        self.lbl_tipo.setObjectName("tipo")
        self.lbl_expl = QtWidgets.QLabel()
        self.lbl_expl.setObjectName("sub")
        self.lbl_expl.setWordWrap(True)
        g.addWidget(self.lbl_tipo, 0, 0, 1, 2, QtCore.Qt.AlignLeft)
        g.addWidget(self.lbl_expl, 1, 0, 1, 2)
        self.v_orb = self._filas(g, 2, ["Velocidad", "Vuelta completa", "Radio de la huella", "Pase más largo posible"])
        col.addWidget(f)

        col.addStretch()

        self._escena()
        self.timer_calc = QtCore.QTimer(self)
        self.timer_calc.setSingleShot(True)
        self.timer_calc.timeout.connect(self._calcular)
        self._cambiar_region()
        self._calcular()
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.cuadro)
        self.timer.start(DT_MS)

    def _seccion(self, texto):
        l = QtWidgets.QLabel(texto)
        l.setObjectName("seccion")
        return l

    def _filas(self, g, desde, claves):
        valores = []
        for k, clave in enumerate(claves):
            a = QtWidgets.QLabel(clave)
            a.setObjectName("clave")
            b = QtWidgets.QLabel("–")
            b.setObjectName("valor")
            b.setAlignment(QtCore.Qt.AlignRight)
            g.addWidget(a, desde + k, 0)
            g.addWidget(b, desde + k, 1)
            valores.append(b)
        return valores

    def _escena(self):
        pl = self.pl
        pl.set_background(FONDO)
        self.actores_tierra = [pl.add_mesh(pv.Sphere(radius=1.0, theta_resolution=180, phi_resolution=120),
                                           color=C_TIERRA, smooth_shading=True, ambient=0.45, diffuse=0.6,
                                           specular=0.05)]
        for lat in range(-60, 61, 30):
            pts = [ll2xyz(lat, lo, 1.006) for lo in np.linspace(-180, 180, 181)]
            self.actores_tierra.append(pl.add_mesh(polilinea(pts), color=C_GRILLA,
                                                   opacity=0.75 if lat == 0 else 0.35,
                                                   line_width=1.6 if lat == 0 else 1.0))
        for lon in range(-180, 180, 30):
            pts = [ll2xyz(la, lon, 1.006) for la in np.linspace(-90, 90, 91)]
            self.actores_tierra.append(pl.add_mesh(polilinea(pts), color=C_GRILLA, opacity=0.35, line_width=1.0))
        self.actores_tierra.append(pl.add_mesh(polilinea([ll2xyz(a, b, 1.008) for a, b in SUDAMERICA]),
                                               color=C_CONT, opacity=0.45, line_width=1.5))
        for contorno in (ARGENTINA, TIERRA_DEL_FUEGO):
            self.actores_tierra.append(pl.add_mesh(polilinea([ll2xyz(a, b, 1.01) for a, b in contorno]),
                                                   color=C_ARG, line_width=3, render_lines_as_tubes=True))
        self.estaciones = []
        for nombre, (la, lo) in TODAS.items():
            base = C_CBA if nombre == "Córdoba" else C_OTRAS
            act = pl.add_mesh(pv.Sphere(radius=0.022 if nombre == "Córdoba" else 0.016,
                                        center=ll2xyz(la, lo, 1.012)), color=base, lighting=False)
            self.actores_tierra.append(act)
            self.estaciones.append((nombre, ll2xyz(la, lo), act, base))
        n_t, n_a = 300, 15
        idx = np.arange(n_t * n_a).reshape(n_t, n_a)
        caras = np.column_stack([np.full((n_t - 1) * (n_a - 1), 4), idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(),
                                 idx[1:, 1:].ravel(), idx[1:, :-1].ravel()]).ravel()
        self.traza = pv.PolyData(np.zeros((n_t * n_a, 3)), faces=caras)
        edad = np.linspace(1, 0, n_t)[:, None]
        ancho = np.linspace(-1, 1, n_a)[None, :]
        alfa = 95 * (1 - edad) ** 1.8 * (1 - np.abs(ancho) ** 3)
        rgb = np.array([int(C_TRAZA[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)
        rgba = np.zeros((n_t * n_a, 4), np.uint8)
        rgba[:, :3] = rgb
        rgba[:, 3] = alfa.ravel().astype(np.uint8)
        self.traza.point_data["rgba"] = rgba
        self.actor_traza = pl.add_mesh(self.traza, scalars="rgba", rgba=True, lighting=False,
                                       show_scalar_bar=False)
        self.n_t, self.n_a = n_t, n_a
        self.orbita = polilinea(np.zeros((241, 3)))
        pl.add_mesh(self.orbita, color=C_ORBITA, line_width=3, render_lines_as_tubes=True)
        self.huella = polilinea(np.zeros((181, 3)))
        pl.add_mesh(self.huella, color=C_HUELLA, line_width=3, render_lines_as_tubes=True)
        self.actor_sat = pl.add_mesh(pv.Sphere(radius=0.03), color=C_SAT, lighting=False)
        pl.enable_anti_aliasing("fxaa")
        self._camara_lista = False

    def centrar(self):
        self.pl.camera_position = [tuple(ll2xyz(-33, -64, 7.0)), (0, 0, 0), (0, 0, 1)]
        self.pl.camera.view_angle = 30
        self._camara_lista = True

    def _cambiar_region(self, _=None):
        self.region = REGIONES[self.cmb_region.currentText()]
        for nombre, _, act, _ in self.estaciones:
            act.SetVisibility(nombre in self.region)
        self.lbl_region.setText(DESCRIPCION[self.cmb_region.currentText()])
        nombre = self.cmb_region.currentText().upper()
        self.lbl_sec_region.setText(f"{nombre} ({len(self.region)} ESTACIONES)")
        self._programar_calculo()

    def _programar_calculo(self, _=None):
        self.timer_calc.start(40)

    def _calcular(self):
        inc, alt, msk = self.c_inc.valor(), self.c_alt.valor(), self.c_msk.valor()
        for b, v in self.presets:
            b.setChecked(abs(inc - v) < 0.05)
        if inc < 0.5 or inc > 179.5:
            tipo, color, fondo = "Ecuatorial", "#B5D4F4", "#0C2A46"
            expl = "Va siempre sobre el ecuador: desde Argentina no se ve nunca."
        elif inc <= 90:
            tipo, color, fondo = "Prógrada", "#9FE1CB", "#0B3328"
            expl = "Gira en el mismo sentido que la Tierra (hacia el este). Inclinación menor que 90°."
        else:
            tipo, color, fondo = "Retrógrada", "#F5C4B3", "#3D1A0F"
            expl = ("Gira en contra de la Tierra (hacia el oeste). Inclinación mayor que 90°, "
                    "como las heliosincrónicas.")
        self.lbl_tipo.setText(tipo)
        self.lbl_tipo.setStyleSheet(f"color:{color}; background:{fondo};")
        self.lbl_expl.setText(expl)
        st = estadisticas(alt * 1000, inc, msk, self.region, self.chk_refr.isChecked())
        for lbl, txt in zip(self.v_orb, [f"{num(st['vel'], 2)} km/s", f"{num(st['periodo'], 1)} min",
                                         f"{num(st['huella'])} km", f"{num(st['pase_max'], 1)} min"]):
            lbl.setText(txt)
        c, a = st["cba"], st["arg"]
        for lbl, txt in zip(self.v_cba, [num(c[0], 1), f"{num(c[1], 1)} min", f"{num(c[2])} min"]):
            lbl.setText(txt)
        for lbl, txt in zip(self.v_arg, [num(a[0], 1), f"{num(a[1], 1)} min", f"{num(a[2])} min"]):
            lbl.setText(txt)
        self.lbl_total.setText(f"{num(a[2] / 60, 2)} h por día")

    def cuadro(self):
        if not self._camara_lista:
            self.centrar()
        if self.chk_run.isChecked():
            self.t += self.c_vel.valor() * DT_MS / 1000
        t = self.t
        h, inc, msk = self.c_alt.valor() * 1000, np.radians(self.c_inc.valor()), self.c_msk.valor()
        r = 1 + h / RE
        n = np.sqrt(MU / (RE + h) ** 3)
        ang_tierra = WE * t
        seguir = self.chk_seg.isChecked()
        rot_orbita = -ang_tierra if seguir else 0.0
        rot_tierra = 0.0 if seguir else ang_tierra
        for actor in self.actores_tierra:
            actor.SetOrientation(0, 0, np.degrees(rot_tierra))
        uu = np.linspace(0, 2 * np.pi, 241)
        self.orbita.points = rot_z(eci(uu, inc, RAAN0, r), rot_orbita).T
        sat = rot_z(eci(n * t, inc, RAAN0, r), rot_orbita)
        self.actor_sat.SetPosition(*sat)
        s = sat / np.linalg.norm(sat)
        a1 = np.cross([0, 0, 1], s) if abs(s[2]) < 0.95 else np.cross([1, 0, 0], s)
        a1 /= np.linalg.norm(a1)
        b1 = np.cross(s, a1)
        lam = radio_huella(h, msk, self.chk_refr.isChecked())
        f = np.linspace(0, 2 * np.pi, 181)
        self.huella.points = (1.012 * (np.outer(s, np.full_like(f, np.cos(lam)))
                                       + np.sin(lam) * (np.outer(a1, np.cos(f)) + np.outer(b1, np.sin(f))))).T
        ven = []
        for nombre, p, act, base in self.estaciones:
            if nombre not in self.region:
                continue
            ve = np.arccos(np.clip(np.dot(rot_z(p, rot_tierra), s), -1, 1)) <= lam
            act.prop.color = C_VE if ve else base
            if ve:
                ven.append(nombre)

        tt = t - np.linspace(1.5 * 2 * np.pi / n, 0, self.n_t)
        pasado = eci(n * tt, inc, RAAN0, 1.0)
        c, sn = np.cos(-WE * tt), np.sin(-WE * tt)
        fijo = rot_z(np.array([c * pasado[0] - sn * pasado[1], sn * pasado[0] + c * pasado[1], pasado[2]]),
                     rot_tierra).T
        avance = np.gradient(fijo, axis=0)
        normal = np.cross(fijo, avance)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-12
        phi = np.linspace(-lam, lam, self.n_a)
        pts = 1.004 * (np.cos(phi)[None, :, None] * fijo[:, None, :]
                       + np.sin(phi)[None, :, None] * normal[:, None, :])
        self.traza.points = pts.reshape(-1, 3)
        self.actor_traza.SetVisibility(self.chk_traza.isChecked())

        dia, resto = divmod(t, 86400)
        self.v_ahora[0].setText(f"día {int(dia) + 1}, {int(resto // 3600):02d}:{int(resto % 3600 // 60):02d} h")
        self.v_ahora[1].setText("Sí" if ven else "No")
        self.v_ahora[1].setStyleSheet(f"color:{C_VE if ven else '#9AA3AD'};")
        self.v_ahora[2].setText(", ".join(ven) if ven else "ninguna")
        self.pl.render()

    def closeEvent(self, ev):
        self.timer.stop()
        self.pl.close()
        super().closeEvent(ev)


def main():
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(ESTILO)
    v = Ventana()
    zona = app.primaryScreen().availableGeometry()
    v.resize(int(zona.width() * 0.85), int(zona.height() * 0.85))
    v.move(zona.x() + int(zona.width() * 0.075), zona.y() + int(zona.height() * 0.075))
    v.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
