# Proyecto Integrador: transponder de RF para CubeSat

**Diseño, simulación e integración de la cadena de amplificación de un transponder de RF para aplicación en CubeSat**

Mendes Rosa, Agustín · Monja, Ernesto Joaquín
Director: Esp. Ing. Carlos R. Leguizamón · Co-director: Ing. Mayco N. Orellano
LIADE, FCEFyN, UNC

## Compilación

El informe compila con **pdflatex + biber** a través de `latexmk`.

- **VSCode:** con la extensión *LaTeX Workshop* alcanza con abrir la carpeta y guardar `main.tex` (la receta está en `.vscode/settings.json`).
- **Terminal:** `latexmk main.tex` (la configuración está en `.latexmkrc`). Para limpiar: `latexmk -c`.
- **MiKTeX:** la primera vez puede pedir instalar paquetes (`biblatex`, `babel-spanish`, `titlesec`, `psnfss`, `pdfpages`, etc.); aceptar la instalación automática.

## Estructura

El formato sigue el *Manual de Estilo para Informe Final del PI* (v1.6, 2025).

```
main.tex                      Documento principal (preámbulo, formato y orden)
bibliografia.bib              Libros con ISBN (keywords = {libro}) y demás referencias
secciones/
  preliminares/               Portada, Tribunal, Director, Dedicatoria, Agradecimientos,
                              Resumen/Abstract/Resumo, Lista de Símbolos y Convenciones
                              (incluye el Glosario)
  01_introduccion.tex         Cap. 1  Introducción (títulos del manual)
  parte1_marco_teorico/       Parte I   Caps. 2 a 5  (fusión de las dos PS)
  parte2_marco_metodologico/  Parte II  Caps. 6 a 14 (un capítulo por objetivo de la SAT;
                              el 14 es la Descripción del modelo experimental)
  parte3_resultados_conclusiones/  Parte III  Resultados y Conclusiones (sin número)
anexos/                       Anexo I, II, III y Anexo del Proyecto Integrador (SAT e informes mensuales)
Figuras/                      Imágenes en escala de grises, una subcarpeta por tema
docs/referencia/              SAT e informes de las PS (PDF)
docs/hojas_de_datos/          Hojas de datos de los componentes
scripts/                      Scripts de cálculo y de figuras (Python / Octave)
simulaciones/                 Proyectos de Qucs / LTspice / ADS
pcb/                          Proyecto de la placa (KiCad / Altium)
```

## Convenciones

- Etiquetas: `cap:`, `sec:`, `fig:`, `tab:`, `eq:`, `anx:`. Prefijos: `sec:mt_` (Marco Teórico) y `sec:mm_` (contenido de las PS que pasó al Marco Metodológico).
- El Marco Teórico no puede citar al Marco Metodológico (sí a los anexos).
- Todas las figuras y tablas llevan la fuente en el epígrafe: `(Fuente: Propia)` o `(Fuente: origen \cite{...})`.
- Fuente: `\fuentetimestrue` (Times 11, como pide el manual) o `\fuentetimesfalse` (Latin Modern), en `main.tex`.
- El archivo final se entrega como «Informe PI MendesRosa-Monja versión x-x.pdf» (máximo 10 MB), firmado.
- Glosario: `\gl{texto}{clave}` en el texto y `\glentrada{clave}{término}{definición}` en `secciones/preliminares/07_simbolos_convenciones.tex`.
- Datos pendientes: `\pendiente{texto}` (se ve en negrita entre corchetes).
- Decimales con coma; en modo matemático, `1{,}5`.
- Las figuras vectoriales del marco teórico (`Figuras/marco_teorico/*.pdf`) se recortaron de los PDF de las PS; si se recuperan las fuentes TikZ o los scripts originales conviene reemplazarlas.
