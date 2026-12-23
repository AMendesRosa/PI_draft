# Proyecto Integrador: transponder de RF para CubeSat

**Diseño, simulación e integración de la cadena de amplificación de un transponder de RF para aplicación en CubeSat**

Mendes Rosa, Agustín · Monja, Ernesto Joaquín
Director: Esp. Ing. Carlos R. Leguizamón · Co-director: Ing. Mayco N. Orellano
LIADE, FCEFyN, UNC

## Estructura

El formato sigue el *Manual de Estilo para Informe Final del PI* (v1.6, 2025).

```
main.tex                      Documento principal (preámbulo, formato y orden)
bibliografia.bib              Libros con ISBN (keywords = {libro}) y demás referencias
secciones/
  preliminares/               Portada, Tribunal, Director, Dedicatoria, Agradecimientos,
                              Resumen/Abstract/Resumo, Lista de Símbolos y Convenciones
                              (incluye el Glosario)
  01_introduccion.tex         Cap. 1  Introducción
  parte1_marco_teorico/       Parte I   Caps. 2 a 6  
  parte2_marco_metodologico/  Parte II  Caps. 7 a 15
  parte3_resultados_conclusiones/  Parte III  Resultados y Conclusiones
anexos/                       Anexo I, II, III y Anexo del Proyecto Integrador
Figuras/                      Imágenes, una subcarpeta por tema
docs/proyecto/                SAT, informes de las PS e informe de la etapa previa
docs/hojas_de_datos/          Hojas de datos, una carpeta por fabricante
docs/referencias/             Documentos citados, por tema
scripts/                      Scripts de cálculo y de figuras (Python)
simulaciones/                 Proyectos de Qucs / ADISimPLL / scripts de Python
                              (los .s2p del PE4312 no se versionan por la licencia de pSemi: cada uno los descarga de psemi.com y los copia en simulaciones/cadena/)
pcb/                          Proyecto de la placa (KiCad)
```

## Documentos de trabajo

- [Plan de pasos del PI](https://docs.google.com/spreadsheets/d/1xLB5UqAF3ZnbmflwSHRsosD-wXXDMuvBSAn4WRy7rpE/edit?gid=1813373854#gid=1813373854): tareas, responsables y estado.
