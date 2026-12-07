# UNSAAC - Algoritmos Avanzados (2026-II)

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![LaTeX](https://img.shields.io/badge/LaTeX-pdflatex-green?logo=latex&logoColor=white)
![UNSAAC](https://img.shields.io/badge/UNSAAC-Informatica%20y%20Sistemas-red)
![Status](https://img.shields.io/badge/Status-Activo-success)
![License](https://img.shields.io/badge/License-MIT-green)

**Universidad Nacional de San Antonio Abad del Cusco**  
*Facultad de Ingeniería Eléctrica, Electrónica, Informática y Mecánica*  
*Escuela Profesional de Ingeniería Informática y de Sistemas*

</div>

---

## 📌 Presentación del Repositorio

Este repositorio contiene el desarrollo completo, experimental y riguroso de las guías de laboratorio de la asignatura **Algoritmos Avanzados** (Semestre Académico 2026-II), a cargo del docente **Dr. Héctor Eduardo Ugarte Rojas**.

Cada laboratorio incluye:
* 📄 **Guías oficiales e informes técnicos:** Documentos formales en PDF generados con tipografía APA 7, índices interactivos completos (TOC, LOF, LOT y marcadores PDF) y paquetes compatibles con Overleaf.
* 🐍 **Implementaciones en Python desacopladas:** Código estructurado, tipado y modular listo para ejecución local o en la nube.
* 📓 **Notebooks interactivos reproducibles:** Cuadernos `.ipynb` ejecutables en JupyterLab, VS Code y Google Colab.
* 🧪 **Baterías experimentales y casos límite:** Verificación rigurosa de cotas matemáticas, razones de aproximación, invariantes y garantías teóricas.
* 📊 **Evidencia empírica respaldada:** Gráficos estadísticos en alta resolución y tablas de resultados en formato CSV.

---

## 👥 Integrantes del Equipo (Grupo 5)

| N.° | Apellidos y Nombres | Código | Correo Institucional |
| :---: | :--- | :--- | :--- |
| 1 | Choquenaira Quispe, Noe Franklin | 133962 | `133962@unsaac.edu.pe` |
| 2 | Porroa Sivana, Yeni Ruth | 120893 | `120893@unsaac.edu.pe` |
| 3 | Quispe Rimachi, Romario | 164257 | `164257@unsaac.edu.pe` |
| 4 | Yaranga Achahui, Aldo | 103179 | `103179@unsaac.edu.pe` |

---

## 📋 Resumen de Laboratorios Desarrollados

| Laboratorio | Tema Central | Algoritmos y Métodos | Garantías / Cotas |
| :---: | :--- | :--- | :--- |
| **Lab 01** | Complejidad y Análisis Empírico | Búsquedas, ordenamientos, Subset Sum recursivo vs. poda | Análisis asintótico y tiempos reales |
| **Lab 02** | Scheduling en Máquinas Paralelas ($Pm \parallel C_{\max}$) | List Scheduling (LS), Longest Processing Time (LPT), Branch & Bound exacto | Cota de Graham: $r \le 2 - \frac{1}{m}$ (LS) y $r \le \frac{4}{3} - \frac{1}{3m}$ (LPT) |
| **Lab 03** | Aproximación Avanzada: Vertex Cover y FPTAS | Algoritmo 2-Aproximado por Matching Maximal, DP por Valores, Knapsack FPTAS con escalamiento $K = \frac{\varepsilon V_{\max}}{n}$ | Vertex Cover: $|C| \le 2\,\text{OPT}$<br>FPTAS: $\text{ALG}_\varepsilon \ge (1-\varepsilon)\,\text{OPT}$, $O(n^3/\varepsilon)$ |
| **Lab 04** | Montículos de Fibonacci y Análisis Amortizado | Montículo de Fibonacci con punteros circulares, consolidación por grados, cortes en cascada, `heapq` perezoso y Dijkstra | Potencial: $\Phi(H) = t(H) + 2m(H)$<br>`insert`: $O(1)$, `decrease-key`: $O(1)$, `extract-min`: $O(\log n)$<br>Dijkstra: $O(|E| + |V|\log |V|)$ |
| **Lab 05** | Splay Trees y Árboles Dinámicos Link-Cut | Splay Tree autoajustable, partición en caminos preferidos, Link-Cut Forest con punteros virtuales (*path-parent*), reversión perezosa, sumas de camino | Potencial Sleator-Tarjan: $O(\log n)$ amortizado por operación<br>9 invariantes estructurales validadas al 100%<br>15,000 operaciones diferenciales con 0 discrepancias frente a BFS |
| **[Lab 06](lab_06/)** | Algoritmos de Teoría de Números y Aritmética Modular | MCD Euclides clásico y extendido ($ax+by=d$), Inversos modulares, Congruencias lineales, Exponenciación binaria modular ($O(\log b)$) y Teorema Chino del Resto (TCR) analítico con traza | Teorema de Lamé: $k \le 5\log_{10}(\min(a,b)) + 1$<br>Bezout: $ax \equiv d \pmod m$<br>Potencia rápida: $\le 2\lfloor\log_2 b\rfloor$ mults vs $b-1$<br>TCR: solución única $\pmod M$ con $\gcd(m_i, m_j)=1$ |
| **[Lab 07](lab_07/)** | Primalidad, Grupos y Algoritmos Probabilísticos | División de prueba, test de Fermat, Miller–Rabin con conteo de cuadrados modulares, generación de probables primos (16 a 1024 bits) y análisis de testigos/mentirosos | Error de Miller–Rabin: $\le 4^{-r}$ para $r$ bases independientes<br>Números de Carmichael (561, 1105, 1729) engañan a Fermat<br>Suite de 32 pruebas unitarias al 100% |
| **[Lab 08](lab_08/)** | FFT, Polinomios y Transformadas sobre Campos Finitos | Convolución directa $\Theta(mn)$, FFT recursiva Cooley–Tukey, FFT iterativa con *bit-reversal*, IFFT por conjugación, NTT/INTT modular ($p = 998244353$ y $p = 17$) | Multiplicación de polinomios en $\Theta(N\log N)$<br>NTT exacta en $\mathbb{F}_p$ (sin redondeo); FFT limitada por la mantisa IEEE 754<br>Suite de 21 pruebas unitarias al 100% |
| **[Lab 09](lab_09/)** | Algoritmos de compresión sin pérdida | Huffman clásico y canónico (formato `CMP9`), RLE binario (`>BH`) y LZ77 con ventana deslizante de 4 KiB | Cota de Shannon: $H(X) \le L < H(X)+1$<br>Eficiencia de $99.16\%$ en texto español; $85.75\%$ de ahorro con LZ77 y $99.94\%$ con RLE en símbolo único<br>Suite de 24 pruebas unitarias (14 casos mínimos) al 100% |
| **[Lab 10](lab_10/)** | Cifrado de clave pública: RSA y curvas elípticas | RSA educativo con descifrado directo y por TCR, aritmética en curvas de Weierstrass sobre $\mathbb{F}_p$ (suma, doble y suma, orden de puntos), ECDH/ECDSA didácticos y esquemas modernos con `cryptography` (RSA-OAEP, RSA-PSS, ECDH+HKDF, ECDSA P-256) | RSA: $m \equiv c^{d} \pmod n$; TCR $1.65\times$ más rápido a 255 bits<br>Doble y suma en $O(\log k)$: $13P$ en 5 pasos frente a 12<br>P-256 (~128 bits) vs. RSA-2048 (~112 bits): clave pública DER de 91 B frente a 294 B<br>Suite de 15 pruebas unitarias al 100% |

---

## 📂 Estructura del Repositorio

```text
UNSAAC-algoritmos-avanzados/
│
├── lab_01/                                     # Laboratorio 01: Complejidad y Experimentación
│   ├── Guia 01.pdf                             # Guía oficial del laboratorio
│   ├── INFORME_Y_GUIA_EJECUCION.md             # Informe técnico detallado
│   ├── README.md                               # Documentación rápida del Lab 01
│   ├── Laboratorio_01_Grupo5.ipynb             # Notebook Jupyter reproducible
│   ├── ejecutar_todo.py                        # Script maestro de ejecución (Python)
│   ├── ejecutar_todo.bat                       # Ejecución directa en Windows (Batch)
│   ├── resuelto_*.py                           # Ejercicios resueltos (Crecimiento, Búsquedas, Subset Sum)
│   ├── propuesto_*.py                          # Ejercicios propuestos (Ordenamientos, Límite exponencial)
│   ├── *.png                                   # Figuras generadas automáticamente
│   └── *.csv / *.json                          # Resultados experimentales exportados
│
├── lab_02/                                     # Laboratorio 02: Scheduling en Máquinas Paralelas (Pm || Cmax)
│   ├── Guia 02.pdf                             # Guía oficial del laboratorio
│   ├── informe_GUIA_02.pdf                     # Informe técnico final
│   ├── informe_GUIA_02.zip                     # Fuentes completas en LaTeX (.tex)
│   ├── README.md                               # Documentación técnica y suite de pruebas del Lab 02
│   ├── colab/                                  # Notebook para Google Colab
│   └── codigo py/                              # Suite modular de 14 scripts
│       ├── ejecutar_todo.py                    # Ejecutor maestro de los 14 scripts
│       ├── 01 a 03 (algoritmos)                # List Scheduling, LPT, Branch & Bound
│       ├── 04_pruebas_factibilidad.py          # Suite de pruebas unitarias y casos límite (300 instancias)
│       ├── 05 a 14 (experimentos)              # Complejidad, cotas de Graham, escalabilidad y dominancia
│       ├── figuras/                            # Gráficos en alta resolución
│       └── resultados/                         # Archivos CSV con métricas empíricas + instancias.json
│
├── lab_03/                                     # Laboratorio 03: Vertex Cover, PTAS y FPTAS
│   ├── Guia 03.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat                    # Compilación automática del informe con 1 solo clic
│   ├── modo_en_vivo.bat                        # Compilador vigilante en tiempo real (Ctrl + S)
│   │
│   ├── codigo y notebook de lab_03/            # Código y experimentación empírica
│   │   ├── grupo 5 guia 03.ipynb               # Notebook interactivo oficial (Jupyter y Colab)
│   │   ├── generate_lab03_notebook.py          # Generador y ejecutor de la suite experimental completa
│   │   ├── README.md                           # Documentación de la suite de código
│   │   ├── resultados_lab03.zip                # Respaldo completo de resultados
│   │   ├── figuras/                            # Figuras individuales y paneles consolidados
│   │   └── resultados/                         # Datasets de salida (CSV y resumen)
│   │
│   └── informe pdf de lab_03/                  # Informe académico formal en LaTeX (APA 7)
│       ├── main.tex                            # Archivo maestro central
│       ├── main.pdf                            # Documento PDF único y definitivo
│       ├── informe_overleaf.zip                # Paquete modular listo para Overleaf
│       ├── compilar.bat / compilar.py          # Script de compilación multi-pasada
│       ├── iniciar_modo_en_vivo.bat            # Auto-compilación continua
│       ├── figuras/                            # Gráficos y escudo institucional de la UNSAAC
│       └── secciones/                          # Estructura modular correlativa
│
├── lab_04/                                     # Laboratorio 04: Montículos de Fibonacci y Análisis Amortizado
│   ├── Guia 04.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat                    # Compilador directo del informe PDF
│   ├── modo_en_vivo.bat                        # Compilador en tiempo real con recarga continua
│   │
│   ├── colab/                                  # Entorno para Google Colab y Jupyter
│   │   ├── grupo 5 guia 04.ipynb               # Cuaderno interactivo con salidas incrustadas
│   │   ├── README.md                           # Guía de ejecución en la nube
│   │   └── resultados_lab04.zip                # Paquete de evidencias y tablas
│   │
│   ├── codigo py/                              # Scripts en Python puro modulares
│   │   ├── resuelto_01_potencial.py            # Ejercicio Resuelto 1: Potencial y costo amortizado
│   │   ├── resuelto_02_consolidacion.py        # Ejercicio Resuelto 2: Consolidación por grado
│   │   ├── resuelto_03_heapq_perezoso.py       # Ejercicio Resuelto 3: Cola de prioridad heapq perezosa
│   │   ├── propuesto_01_fibonacci_heap.py      # Ejercicio Propuesto 1: FibonacciHeap, 8 invariantes y 7 pruebas
│   │   ├── propuesto_02_comparacion_dijkstra.py# Ejercicio Propuesto 2: Benchmarks A, B, C y Dijkstra
│   │   ├── ejecutar_todo.py                    # Ejecutor maestro de todos los ejercicios
│   │   ├── ejecutar_todos.bat                  # Lanzador batch para Windows
│   │   ├── generate_lab04_notebook.py          # Generador del cuaderno Jupyter
│   │   ├── figuras/                            # 5 gráficos generados en 300 DPI
│   │   └── resultados/                         # Tablas CSV de resultados y métricas
│   │
│   └── latex/                                  # Informe académico en LaTeX (APA 7)
│       ├── main.tex                            # Documento maestro
│       ├── main.pdf                            # PDF compilado final
│       ├── compilar.py / compilar.bat          # Compilador automatizado 2-pass
│       ├── watch_live.py / iniciar_*.bat       # Modo en vivo con debounce
│       ├── informe_overleaf.zip                # Paquete comprimido para Overleaf
│       ├── figuras/                            # Gráficos y escudo institucional
│       └── secciones/                          # Secciones del informe (00 a 05)
│
├── lab_05/                                     # Laboratorio 05: Splay Trees y Árboles Dinámicos Link-Cut
│   ├── Guia 05.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat                    # Compilador directo del informe PDF
│   ├── modo_en_vivo.bat                        # Compilador continuo en tiempo real
│   ├── README.md                               # Documentación técnica completa de Lab 05
│   │
│   ├── colab/                                  # Entorno interactivo para Google Colab y Jupyter
│   │   ├── grupo 5 guia 05.ipynb               # Cuaderno interactivo oficial con 23 celdas pre-ejecutadas
│   │   ├── generate_lab05_notebook.py          # Script generador y pre-ejecutor del cuaderno
│   │   └── README.md                           # Instrucciones de uso en Google Colab
│   │
│   ├── codigo py/                              # Suite modular en Python 3.12 puro
│   │   ├── splay_tree.py                       # Clase SplayTree con rotaciones, splay, split y join
│   │   ├── reference_forest.py                 # Modelo BFS canónico (oráculo de pruebas)
│   │   ├── link_cut_tree.py                    # Implementación integral de LinkCutForest y 9 invariantes
│   │   ├── visualizations.py                   # Generador gráfico de figuras didácticas de splay y EXPOSE
│   │   ├── lab05_pipeline.py                   # Pipeline experimental completo (Escenarios A, B y C)
│   │   ├── ejecutar_todo.py                    # Ejecutor maestro de todo el laboratorio
│   │   ├── resuelto_*.py                       # Scripts ejecutables de ejercicios resueltos 1, 2 y 3
│   │   ├── propuesto_*.py                      # Scripts ejecutables de ejercicios propuestos 1 y 2
│   │   ├── figuras/                            # Figuras de alta resolución exportadas
│   │   ├── resultados/                         # Archivos CSV de métricas experimentales
│   │   └── trazas/                             # Logs de auditoría JSONL de secuencias diferenciales
│   │
│   └── latex/                                  # Informe académico formal en LaTeX (APA 7)
│       ├── main.tex                            # Documento maestro
│       ├── main.pdf                            # PDF compilado final (1341 KB)
│       ├── compilar.py / compilar.bat          # Compilador automatizado 2-pass
│       ├── watch_live.py / iniciar_*.bat       # Modo en vivo con debounce
│       ├── figuras/                            # 20 figuras de alta resolución y escudo UNSAAC
│       └── secciones/                          # Secciones modulares del informe (00 a 06)
│
├── lab_06/                                    # Laboratorio 06: Algoritmos de Teoría de Números y Aritmética Modular
│   ├── Guia 06.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat                    # Compilador directo del informe PDF
│   ├── modo_en_vivo.bat                        # Compilador continuo en tiempo real
│   ├── README.md                               # Documentación técnica y matriz de integrantes de Lab 06
│   │
│   ├── colab/                                  # Entorno interactivo para Google Colab y Jupyter
│   │   ├── grupo 5 guia 06.ipynb               # Cuaderno interactivo oficial con salidas y gráficos inline
│   │   └── README.md                           # Guía para abrir y ejecutar en Google Colab
│   │
│   ├── python/                                 # Suite modular en Python 3.12 puro
│   │   ├── number_theory.py                    # Biblioteca central (MCD, Euclides Ext, congruencias, TCR)
│   │   ├── test_number_theory.py               # Suite automatizada de 34 pruebas unitarias
│   │   ├── ejercicios_resueltos.py             # Implementación de ejercicios resueltos 1, 2 y 3
│   │   ├── case_generator.py                   # Generador determinista de casos de prueba
│   │   ├── experiments.py                      # Batería experimental completa (Escenarios A, B y C)
│   │   ├── figures/                            # 4 figuras estadísticas de alta resolución (300 DPI)
│   │   └── results/                            # Tablas CSV de resultados experimentales y trazas
│   │
│   └── latex/                                  # Informe académico formal en LaTeX (APA 7, 17 páginas)
│       ├── main.tex                            # Documento maestro
│       ├── main.pdf                            # PDF compilado final (17 páginas, sin referencias)
│       ├── compilar.py / compilar.bat          # Compilador automatizado 2-pass con pdflatex
│       ├── watch_live.py / iniciar_*.bat       # Modo en vivo con debounce continuo
│       ├── figuras/                            # Gráficos empíricos y escudo institucional
│       └── secciones/                          # Secciones modulares del informe (00 a 06)
│
├── lab_07/                                    # Laboratorio 07: Primalidad, Grupos y Algoritmos Probabilísticos
│   ├── Guia 07.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat / modo_en_vivo.bat # Compilación directa y continua del informe
│   ├── README.md                               # Documentación técnica y distribución por ramas de Lab 07
│   ├── colab/
│   │   └── grupo 5 guia 07.ipynb               # Cuaderno autónomo con código y salidas incrustados
│   ├── python/                                 # primality.py, 32 pruebas, experimentos, auditoría y renderizadores
│   │   ├── figures/                            # 4 gráficos PNG
│   │   └── results/                            # 10 CSV auditables
│   └── latex/                                  # Informe LaTeX (main.tex / main.pdf) y secciones modulares
│
├── lab_08/                                    # Laboratorio 08: FFT, Polinomios y Transformadas sobre Campos Finitos
│   ├── Guia 08.pdf                             # Guía oficial del laboratorio
│   ├── lab_08(github).pdf                      # Documento técnico de distribución por ramas e integración en GitHub
│   ├── compilar_informe.bat                    # Lanzador del compilador del informe (Windows)
│   ├── README.md / AREA_DE_REVISION.md         # Documentación técnica y área de revisión de Lab 08
│   ├── colab/
│   │   └── grupo 5 guia 08.ipynb               # Cuaderno autónomo de 51 celdas sin %%writefile, salidas inline
│   ├── python/                                 # Suite modular en Python 3.11+
│   │   ├── transforms.py                       # Biblioteca central: convolución, FFT/IFFT, NTT/INTT y contadores
│   │   ├── ejercicios_resueltos.py             # Ejercicios resueltos 1, 2 y 3 de la guía
│   │   ├── case_generator.py                   # Generador determinista de casos y semillas
│   │   ├── test_transforms.py                  # Suite de 21 pruebas unitarias (4 suites)
│   │   ├── experiments.py                      # Escenarios experimentales A, B y C
│   │   ├── verify_results.py                   # Auditoría de los 10 CSV y 3 PNG
│   │   ├── render_report.py                    # Fragmentos LaTeX generados desde código y CSV
│   │   ├── build_notebook.py                   # Generador y ejecutor del cuaderno Colab
│   │   ├── figures/                            # 3 gráficos PNG (tiempo, operaciones y error FFT)
│   │   └── results/                            # 10 CSV de resultados experimentales
│   └── latex/                                  # Informe académico formal en LaTeX (APA 7, 20 páginas)
│       ├── main.tex / main.pdf                 # Documento maestro y PDF compilado
│       ├── compilar.py / compilar.bat          # Validación, renderizado y compilación con pdflatex
│       ├── figuras/                            # Escudo UNSAAC y gráficos del informe
│       └── secciones/                          # Secciones modulares del informe (00 a 07)
│
├── lab_09/                                     # Laboratorio 09: Algoritmos de compresión sin pérdida
│   ├── Guia 09.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat / modo_en_vivo.bat # Compilación automática y continua del informe
│   ├── README.md / AREA_DE_REVISION.md         # Documentación técnica y distribución por ramas de Lab 09
│   ├── colab/
│   │   └── grupo 5 guia 09.ipynb               # Cuaderno autónomo de 58 celdas sin %%writefile, SVG y HTML inline
│   ├── python/                                 # Biblioteca CMP9 y suite modular en Python 3.11+
│   │   ├── compression.py                      # Interfaz Compressor, Huffman canónico, RLE y LZ77 (formato CMP9)
│   │   ├── cli.py / ejercicios_resueltos.py    # CLI con verificación SHA-256 y 3 ejercicios resueltos
│   │   ├── case_generator.py                   # Corpus determinista de 9 archivos (CC0, incluye PNG zlib)
│   │   ├── test_compression.py                 # Suite de 24 pruebas unitarias (cubre los 14 casos mínimos)
│   │   ├── experiments.py / visualize.py       # Mediciones núcleo (10 rep.), E2E disco, tracemalloc y trazas paso a paso
│   │   ├── verify_results.py                   # Auditoría estricta de los 7 CSV y 6 figuras PNG
│   │   ├── render_report.py / build_notebook.py# Generador unificado de LaTeX y cuaderno Colab autónomo
│   │   ├── datasets/                           # 9 archivos de prueba + PROCEDENCIA_Y_LICENCIAS.md
│   │   ├── figures/                            # 6 gráficos PNG (2 didácticos en paisaje + 4 experimentales)
│   │   └── results/                            # 7 CSV de resultados experimentales y auditoría
│   └── latex/                                  # Informe académico formal en LaTeX (APA 7, 16 páginas)
│       ├── main.tex / main.pdf                 # Documento maestro y PDF compilado
│       ├── compilar.py / compilar.bat          # Validación, renderizado y compilación con pdflatex
│       ├── figuras/                            # Escudo UNSAAC y 6 figuras sincronizadas
│       └── secciones/                          # Secciones modulares del informe (00 a 06)
│
├── lab_10/                                     # Laboratorio 10: Cifrado — RSA y curvas elípticas
│   ├── Guia 10.pdf                             # Guía oficial del laboratorio
│   ├── compilar_informe.bat / modo_en_vivo.bat # Compilación automática y continua del informe
│   ├── README.md / AREA_DE_REVISION.md         # Documentación técnica y distribución por ramas de Lab 10
│   ├── colab/
│   │   └── grupo 5 guia 10.ipynb               # Cuaderno autónomo de 53 celdas sin %%writefile, SVG y HTML inline
│   ├── python/                                 # Biblioteca educativa y esquemas modernos en Python 3.12+
│   │   ├── public_key_lab.py                   # 11 interfaces: RSA/TCR, curvas de Weierstrass en F_p, orden, ECDH/ECDSA
│   │   ├── modern_crypto.py                    # RSA-OAEP, RSA-PSS, ECDH+HKDF y ECDSA P-256 con cryptography
│   │   ├── cli.py / ejercicios_resueltos.py    # CLI (rsa, ecc, slides-ecdsa, modern-rsa, modern-ecc) y 3 resueltos
│   │   ├── test_public_key_lab.py              # Suite de 15 pruebas unitarias (10 propiedades y 12 casos mínimos)
│   │   ├── experiments.py / visualize.py       # Mediciones Nivel A y B (30 rep.) y visualizaciones paso a paso
│   │   ├── verify_results.py                   # Auditoría estricta de los 7 CSV y 6 figuras PNG
│   │   ├── render_report.py / build_notebook.py# Generador de tablas LaTeX y cuaderno Colab autónomo
│   │   ├── figures/                            # 6 gráficos PNG (2 didácticos + 4 experimentales)
│   │   └── results/                            # 7 CSV de resultados experimentales
│   └── latex/                                  # Informe académico formal en LaTeX (APA 7, 21 páginas)
│       ├── main.tex / main.pdf                 # Documento maestro y PDF compilado
│       ├── compilar.py / compilar.bat          # Validación, renderizado y compilación con pdflatex
│       ├── figuras/                            # Escudo UNSAAC y 6 figuras sincronizadas
│       └── secciones/                          # Secciones modulares del informe (00 a 06)
│
├── .gitignore                                  # Exclusión de temporales y compilados
├── requirements.txt                            # Dependencias necesarias
└── README.md                                   # Documentación principal del repositorio
```

---

## 🚀 Requisitos e Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/frankich99/LAB-algoritmos-avanzados.git
   cd LAB-algoritmos-avanzados
   ```

2. **Requisitos de Python:**
   * Python 3.10 o superior.
   * Instalar dependencias:
     ```bash
     pip install -r requirements.txt
     ```

3. **Requisitos para compilar informes LaTeX (opcional):**
   * Distribución TeX (MiKTeX o TeX Live) con `pdflatex`.
   * Alternativamente, subir los archivos `informe_overleaf.zip` directamente a [Overleaf](https://www.overleaf.com).

---

## ⚡ Ejecución Rápida por Laboratorio

### Laboratorio 01: Complejidad Empírica
```bash
cd lab_01
python ejecutar_todo.py
```

### Laboratorio 02: Scheduling en Máquinas Paralelas
```bash
cd "lab_02/codigo py"
python ejecutar_todo.py
python 04_pruebas_factibilidad.py
```

### Laboratorio 03: Vertex Cover, PTAS y FPTAS
```bash
cd "lab_03/codigo y notebook de lab_03"
python generate_lab03_notebook.py
```
* **Compilar informe PDF:** Doble clic en `lab_03/compilar_informe.bat`.

### Laboratorio 04: Montículos de Fibonacci y Análisis Amortizado
```bash
cd "lab_04/codigo py"
python ejecutar_todo.py
```
* **Ejecución modular de ejercicios:**
  ```bash
  python resuelto_01_potencial.py
  python resuelto_02_consolidacion.py
  python resuelto_03_heapq_perezoso.py
  python propuesto_01_fibonacci_heap.py
  python propuesto_02_comparacion_dijkstra.py
  ```
* **Compilar informe PDF:** Doble clic en `lab_04/compilar_informe.bat` o `lab_04/modo_en_vivo.bat`.

### Laboratorio 05: Splay Trees y Árboles Dinámicos Link-Cut
```bash
cd "lab_05/codigo py"
python ejecutar_todo.py
```
* **Ejecución modular de ejercicios:**
  ```bash
  python resuelto_01_splay_instrumentado.py
  python resuelto_02_splay_operaciones.py
  python resuelto_03_bosque_referencia.py
  python propuesto_01_link_cut_tree.py
  python propuesto_02_pruebas_experimentos.py
  python visualizacion_splay.py
  python visualizacion_expose.py
  ```
* **Cuaderno interactivo oficial:** Abrir `lab_05/colab/grupo 5 guia 05.ipynb` en Google Colab o JupyterLab (23 celdas completamente pre-ejecutadas con gráficos y tablas inline).
* **Compilar informe PDF:** Doble clic en `lab_05/compilar_informe.bat` o `lab_05/modo_en_vivo.bat`.

### Laboratorio 06: Algoritmos Fundamentales de Teoría de Números
```bash
cd "lab_06/python"
python test_number_theory.py
python experiments.py
python ejercicios_resueltos.py
```
* **Cuaderno interactivo oficial:** Abrir `lab_06/colab/grupo 5 guia 06.ipynb` en Google Colab o JupyterLab (autónomo, con suite de 34 pruebas y gráficos inline).
* **Compilar informe PDF:** Doble clic en `lab_06/compilar_informe.bat` o `lab_06/modo_en_vivo.bat`.

### Laboratorio 07: Primalidad, Grupos y Algoritmos Probabilísticos
```bash
cd lab_07
python python/ejercicios_resueltos.py
python python/test_primality.py
python python/experiments.py
python python/verify_results.py
```
* **Cuaderno interactivo oficial:** Abrir `lab_07/colab/grupo 5 guia 07.ipynb` en Google Colab o JupyterLab (autónomo, sin `%%writefile`, con salidas inline).
* **Compilar informe PDF:** Doble clic en `lab_07/compilar_informe.bat` o `lab_07/modo_en_vivo.bat`.

### Laboratorio 08: FFT, Polinomios y Transformadas sobre Campos Finitos
```bash
cd lab_08
python python/ejercicios_resueltos.py
python python/test_transforms.py
python python/experiments.py --max-k 14 --repetitions 10
python python/verify_results.py
python latex/compilar.py
```
* **Cuaderno interactivo oficial:** Abrir `lab_08/colab/grupo 5 guia 08.ipynb` en Google Colab o JupyterLab (51 celdas autónomas, sin `%%writefile`, con tablas HTML, gráficos SVG y descarga ZIP de evidencias).
* **Compilar informe PDF:** Doble clic en `lab_08/compilar_informe.bat`.
* **Distribución por ramas:** El plan de trabajo y el protocolo de integración hacia `main` están documentados en [`lab_08/lab_08(github).pdf`](lab_08/lab_08(github).pdf).

| Integrante | Código | Rama Git | Módulo asignado |
| :--- | :---: | :---: | :--- |
| Choquenaira Quispe, Noe Franklin | 133962 | `ramaFranki` | Biblioteca `transforms.py` (FFT/NTT), ejercicios resueltos y secciones teóricas 01 y 03 |
| Porroa Sivana, Yeni Ruth | 120893 | `ramaYeni` | Generador de casos, suite de 21 pruebas y secciones 02 y 05 (12 preguntas) |
| Quispe Rimachi, Romario | 164257 | `RamaRomario` | Escenarios A/B/C, 10 CSV, 3 figuras, auditoría y sección 04 |
| Yaranga Achahui, Aldo | 103179 | `ramaAldo` | Informe LaTeX APA 7 (20 páginas), cuaderno Colab, `build_notebook.py`, `render_report.py` y conclusiones |

### Laboratorio 09: Algoritmos de compresión sin pérdida
```bash
cd lab_09
python python/ejercicios_resueltos.py
python python/test_compression.py
python python/experiments.py
python python/verify_results.py
python latex/compilar.py
```
* **Cuaderno interactivo oficial:** Abrir `lab_09/colab/grupo 5 guia 09.ipynb` en Google Colab o JupyterLab (58 celdas autónomas, sin `%%writefile`, con árbol/trazas SVG, tablas HTML y descarga ZIP).
* **Compilar informe PDF:** Doble clic en `lab_09/compilar_informe.bat` o `lab_09/modo_en_vivo.bat`.

| Integrante | Código | Rama Git | Módulo asignado |
| :--- | :---: | :---: | :--- |
| Choquenaira Quispe, Noe Franklin | 133962 | `ramaFranki` | Biblioteca central `compression.py` (`CMP9`), `cli.py`, resueltos y secciones 01 y 03 |
| Porroa Sivana, Yeni Ruth | 120893 | `ramaYeni` | Corpus determinista CC0 (`case_generator.py`, `datasets/`), 24 pruebas (`test_compression.py`) y secciones 02 y 05 |
| Quispe Rimachi, Romario | 164257 | `RamaRomario` | Experimentos (`experiments.py`), visualización didáctica (`visualize.py`), auditoría (`verify_results.py`), 7 CSV, 6 PNG y sección 04 |
| Yaranga Achahui, Aldo | 103179 | `ramaAldo` | `render_report.py`, `build_notebook.py`, cuaderno Colab, informe APA 7 (`main.tex`/`main.pdf`), conclusiones y documentación |

---

### Laboratorio 10: Cifrado — RSA y curvas elípticas
```bash
cd lab_10
python python/ejercicios_resueltos.py
python python/test_public_key_lab.py -v
python python/experiments.py
python python/verify_results.py
python python/cli.py modern-ecc --tamper
python latex/compilar.py
```
* **Cuaderno interactivo oficial:** Abrir `lab_10/colab/grupo 5 guia 10.ipynb` en Google Colab o JupyterLab (53 celdas autónomas, sin `%%writefile` ni `pip`, con 6 gráficos SVG, tablas HTML y descarga ZIP).
* **Compilar informe PDF:** Doble clic en `lab_10/compilar_informe.bat` o `lab_10/modo_en_vivo.bat`.

| Integrante | Código | Rama Git | Módulo asignado |
| :--- | :---: | :---: | :--- |
| Choquenaira Quispe, Noe Franklin | 133962 | `ramaFranki` | Biblioteca educativa `public_key_lab.py`, `modern_crypto.py`, `cli.py`, resueltos y secciones 00, 01 y 03 |
| Porroa Sivana, Yeni Ruth | 120893 | `ramaYeni` | `visualize.py`, 15 pruebas (`test_public_key_lab.py`), figuras didácticas, tablas ECC y secciones 02 y 05 |
| Quispe Rimachi, Romario | 164257 | `RamaRomario` | Experimentos Nivel A y B (`experiments.py`), auditoría (`verify_results.py`), 7 CSV, 4 figuras y sección 04 |
| Yaranga Achahui, Aldo | 103179 | `ramaAldo` | `render_report.py`, `build_notebook.py`, cuaderno Colab, informe APA 7 (`main.tex`/`main.pdf`, 21 págs.), conclusiones y documentación |

---

## 🔬 Aspectos Teóricos Clave Evaluados en Lab 04 a Lab 10

### 1. Montículos de Fibonacci y Análisis Amortizado (Lab 04)
* **Función de Potencial Contable:** Definida como $\Phi(H) = t(H) + 2m(H)$, donde $t(H)$ es el número de árboles en la lista de raíces y $m(H)$ la cantidad de nodos internos marcados.
* **Compensación de Reestructuraciones:** Cada inserción aporta $+1$ de potencial que amortiza los enlaces durante la consolidación de `extract-min`. Cada nodo marcado acumula $+2$, financiando su corte futuro y desmarcado cuando sufre un corte en cascada ($\Delta \Phi = -1$).
* **Cotas Garantizadas:**
  $$\hat{c}_{\text{insert}} \in O(1), \quad \hat{c}_{\text{union}} \in O(1), \quad \hat{c}_{\text{decrease-key}} \in O(1), \quad \hat{c}_{\text{extract-min}} \in O(\log n)$$

### 2. Splay Trees y Bosques Dinámicos Link-Cut (Lab 05)
* **Descomposición en Caminos Preferidos y Árboles Auxiliares:** El bosque representado se particiona en caminos dirigidos disjuntos en vértices. Cada camino se almacena en un Splay Tree auxiliar cuyo recorrido *in-order* preserva la profundidad relativa de menor a mayor.
* **Punteros Virtuales (*path-parent*):** El puntero `parent` cumple un doble papel fundamental: enlaza nodos dentro del árbol auxiliar y, cuando el padre no reconoce al nodo como hijo (`_is_aux_root`), actúa como conexión virtual hacia el árbol auxiliar superior en el bosque representado.
* **Operación `EXPOSE(v)` y Cota Amortizada $O(\log n)$:** Reconfigura las aristas preferidas para conectar el camino desde la raíz representada hasta $v$ en un único árbol auxiliar con $v$ en su raíz auxiliar. Mediante el análisis potencial de Sleator-Tarjan, cualquier secuencia válida de operaciones sobre el Link-Cut Forest (`link`, `cut`, `connected`, `path_sum`, `make_root`) posee costo amortizado $O(\log n)$.
* **Validación Diferencial Rigurosa:** Contrastación de **15,000 operaciones aleatorias** sobre grafos dinámicos frente a un oráculo canónico BFS (`ReferenceForest`), reportando **0 discrepancias** y garantizando la preservación estricta de **9 invariantes estructurales** en cada paso.

### 3. Teoría de Números, Aritmética Modular y Teorema Chino del Resto (Lab 06)
* **Algoritmo de Euclides Extendido e Identidad de Bézout:** Determina $d = \gcd(a, b)$ y los coeficientes enteros $x, y$ tales que $ax + by = d$. Si $d = 1$, $x$ representa el inverso multiplicativo modular $a^{-1} \pmod b$.
* **Cota de Lamé y Complejidad Logarítmica:** El número de divisiones del algoritmo de Euclides está acotado superiormente por $k \le 5\log_{10}(\min(a,b)) + 1$, alcanzándose el peor caso estrictamente en pares consecutivos de Fibonacci ($F_{k+1}, F_k$), donde todos los cocientes son $q_i = 1$.
* **Exponenciación Binaria Modular (*Square-and-Multiply*):** Reduce el cálculo de $a^b \pmod m$ de $b-1$ multiplicaciones a lo sumo $2\lfloor\log_2 b\rfloor$ multiplicaciones, manteniendo los operandos acotados mediante reducción modular en cada paso y permitiendo cómputos con exponentes de 1024 bits en microsegundos.
* **Teorema Chino del Resto (TCR) Analítico:** Resuelve sistemas de congruencias $x \equiv a_i \pmod{m_i}$ con módulos coprimos dos a dos mediante la construcción de bases ortogonales $e_i = M_i \cdot (M_i^{-1} \pmod{m_i})$, garantizando una solución única módulo $M = \prod m_i$.

### 4. Primalidad Probabilística: Fermat y Miller–Rabin (Lab 07)
* **Test de Fermat y Números de Carmichael:** Si $n$ es primo, $a^{n-1} \equiv 1 \pmod n$ para todo $a$ coprimo con $n$. Los números de Carmichael (561, 1105, 1729) satisfacen esta congruencia para toda base coprima siendo compuestos, por lo que Fermat no es una prueba fiable.
* **Miller–Rabin:** Escribe $n-1 = 2^s d$ con $d$ impar y examina la cadena $a^d, a^{2d}, \dots, a^{2^{s-1}d} \pmod n$. Para un compuesto impar, a lo sumo $1/4$ de las bases son mentirosas, por lo que $r$ bases independientes acotan el error en $4^{-r}$.
* **Evidencia experimental:** 210 probables primos generados con semillas reproducibles, comparación Fermat vs. Miller–Rabin con las mismas 20 bases y tasas de error empíricas contrastadas con la probabilidad exacta y la cota universal.

### 5. FFT, Multiplicación de Polinomios y NTT sobre Campos Finitos (Lab 08)
* **Evaluación–multiplicación–interpolación:** El producto de dos polinomios de longitudes $m$ y $n$ (longitud de salida $m+n-1$) se obtiene evaluando en las $N$ raíces de la unidad ($N$ potencia de dos con *zero padding* para evitar el *aliasing* circular), multiplicando punto a punto e interpolando con la transformada inversa: $\Theta(N\log N)$ frente a $\Theta(mn)$ de la convolución directa.
* **Lemas de cancelación y del signo opuesto:** $\omega_{dN}^{dk} = \omega_N^{k}$ y $\omega_N^{k+N/2} = -\omega_N^{k}$ permiten la recursión de Cooley–Tukey y la versión iterativa *in-place* con permutación por inversión de bits (cada mariposa: 2 productos y 2 sumas/restas).
* **NTT exacta en $\mathbb{F}_p$:** Con $p = 998244353 = 119\cdot 2^{23}+1$ y generador 3 existe una raíz primitiva de orden $N$ para todo $N \mid 2^{23}$; la NTT entrega residuos exactos sin error de redondeo, y la reconstrucción entera con signo exige $p > 2M$ (o CRT con varios módulos).
* **Límite numérico de la FFT compleja:** El error antes de redondear crece con $N$ y con la magnitud de los coeficientes; el primer fallo de redondeo y las discrepancias por saturación de la mantisa IEEE 754 se documentan en `results/primer_fallo_fft.csv` y `results/discrepancias.csv`.

### 6. Compresión sin pérdida: Huffman canónico, RLE y LZ77 (Lab 09)
* **Tamaño real frente a flujo teórico:** Todo flujo autónomo `CMP9` contabiliza $S_c = S_{\text{encabezado}} + S_{\text{metadatos}} + S_{\text{datos}}$; en entradas cortas (`03_pocos_bytes.bin`, $16$ B), aunque $H=L=3.50$ bits/símbolo ($7$ B de datos), los $41$ B de tabla canónica y cabecera elevan el total a $48$ B ($-200\%$).
* **Cota de Shannon y reconstrucción canónica:** En todo el corpus se cumplió $H(X) \le L < H(X)+1$, alcanzando $\eta = 99.16\%$ en texto español ($H = 4.4170$, $L = 4.4543$) y $\eta = 99.58\%$ en patrones repetitivos mediante pares ordenados $(\text{símbolo}, \ell_i)$ sin serializar el árbol.
* **Redundancia estructural y complejidad:** RLE binario comprimió $32\,768$ B homogéneos a $21$ B ($99.94\%$ de ahorro), pero expandió texto heterogéneo a $107\,373$ B; LZ77 ($W=4096$, $\text{max\_match}=18$) logró $85.75\%$ de ahorro en texto español y $87.87\%$ en registros repetitivos, descomprimiendo en $7.2$~ms frente a $58.1$~ms de Huffman en Python puro.
* **Límite entrópico y medición E2E:** En entradas uniformes, pseudoaleatorias y PNG DEFLATE ($H \approx 7.99$ bits/byte), ningún compresor logró ahorro, mientras la lectura/escritura en disco dominó la latencia de archivos rápidos como RLE sobre símbolo único.

### 7. Cifrado de clave pública: RSA y curvas elípticas (Lab 10)
* **RSA y Teorema Chino del Resto:** Con $n = pq$, $e$ coprimo con $\lambda(n)$ y $d \equiv e^{-1} \pmod{\lambda(n)}$, el descifrado por TCR opera módulo $p$ y $q$ por separado; en el caso de diapositiva ($p=11$, $q=17$, $e=7$) coincidió con el descifrado directo en los $187$ residuos y a $255$ bits aceleró la mediana $1.65\times$ ($119.40$ frente a $197.40~\mu$s).
* **Grupo de puntos de una curva elíptica:** Sobre $E: y^2 = x^3 + ax + b$ en $\mathbb{F}_p$ (no singular, $4a^3 + 27b^2 \not\equiv 0$), se validaron clausura y asociatividad en $E(\mathbb{F}_{17})$ ($19$ puntos) y $E(\mathbb{F}_{97})$ ($100$ puntos), con $\mathcal{O}$ como neutro.
* **Doble y suma en $O(\log k)$:** $13P = (16, 4)$ se obtuvo en $5$ pasos frente a $12$ sumas sucesivas, y el costo creció linealmente con los bits del escalar ($115.10$ a $890.00~\mu$s de $4$ a $32$ bits).
* **Esquemas modernos y seguridad:** Con `cryptography`, P-256 generó claves en $0.034$ ms frente a $108.96$ ms de RSA-2048 y redujo la clave pública DER ($91$ vs. $294$ B) y la firma ($71$ vs. $256$ B); RSA-PSS verificó más rápido ($0.054$ vs. $0.176$ ms). La reutilización del nonce $k$ en ECDSA revela la clave privada, por lo que el código didáctico nunca debe usarse en producción.
