# Laboratorio 10: cifrado — RSA y curvas elípticas

**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**  
Docente: Ing. Héctor Eduardo Ugarte Rojas  
Integrantes: Choquenaira Quispe, Noe Franklin (133962); Porroa Sivana, Yeni Ruth (120893); Quispe Rimachi, Romario (164257); Yaranga Achahui, Aldo (103179).

Guía oficial: [`Guia 10.pdf`](Guia%2010.pdf). La entrega integra primitivas educativas validadas y esquemas criptográficos modernos mediante `cryptography`, CLI, campaña experimental en dos niveles (`python/`), informe APA 7 en LaTeX (`latex/`, 21 páginas) y un único cuaderno autónomo ejecutable (`colab/`, 53 celdas pre-ejecutadas).

## Estructura

```text
labo 10/
├── Guia 10.pdf
├── README.md / AREA_DE_REVISION.md / requirements.txt / .gitignore
├── compilar_informe.bat / modo_en_vivo.bat
├── python/
│   ├── public_key_lab.py           11 interfaces educativas (RSA/TCR, Weierstrass F_p, orden, trazas, ECDH/ECDSA didáctico)
│   ├── modern_crypto.py            esquemas estándar con cryptography (RSA-OAEP, RSA-PSS, ECDH+HKDF, ECDSA P-256)
│   ├── cli.py                      CLI: rsa, ecc, slides-ecdsa, modern-rsa, modern-ecc (--tamper, --json)
│   ├── ejercicios_resueltos.py     tres ejercicios resueltos de la sección 8 con aserciones
│   ├── test_public_key_lab.py      15 pruebas unittest (cubre las 10 propiedades y 12 casos mínimos + CLI)
│   ├── visualize.py                visualizaciones didácticas paso a paso (13P en F_17 y curvas/ECDSA F_97)
│   ├── experiments.py              mediciones Nivel A y B (30 rep. con perf_counter_ns + tracemalloc), CSV y PNG
│   ├── verify_results.py           auditoría estricta de 7 CSV y 6 PNG
│   ├── render_report.py            generador de código/salidas resueltas y tablas LaTeX booktabs desde CSV
│   ├── build_notebook.py           constructor y ejecutor inline del cuaderno Colab (53 celdas)
│   ├── results/                    7 datasets CSV auditables
│   └── figures/                    6 gráficos PNG a 300 dpi (2 didácticos + 4 experimentales)
├── latex/
│   ├── main.tex / main.pdf         informe modular APA 7 (21 páginas) y PDF compilado
│   ├── compilar.py / compilar.bat
│   ├── watch_live.py / iniciar_modo_en_vivo.bat
│   ├── figuras/                    escudo y las 6 figuras PNG sincronizadas
│   └── secciones/                  portada, marco teórico con tabla APA 7 de alcance, 3 resueltos,
│                                   2 propuestos, 12 preguntas de análisis y conclusiones (295 palabras)
└── colab/
    └── grupo 5 guia 10.ipynb       único cuaderno autónomo inline (53 celdas, tablas HTML dark-safe y 6 SVG)
```

## Convenciones y alcance de seguridad

1. **Biblioteca educativa (`public_key_lab.py`):** Implementa las 11 funciones mínimas (`egcd`, `inverse_mod`, `generate_rsa_keypair`, `rsa_encrypt_int`, `rsa_decrypt_int`, `rsa_decrypt_crt`, `is_on_curve`, `point_neg`, `point_add`, `scalar_mult`, `point_order`), representa $\mathcal{O}$ mediante `None`, normaliza puntos en $\{0, \dots, p-1\}$ y rechaza curvas singulares ($4a^3 + 27b^2 \equiv 0 \pmod p$), puntos fuera de curva, primos inválidos y booleanos. **Uso exclusivamente académico.**
2. **Esquemas modernos (`modern_crypto.py`):** Delega íntegramente RSA-2048 (`RSAES-OAEP`, `RSASSA-PSS`) y NIST P-256 (`ECDH` + `HKDF-SHA256`, `ECDSA-SHA256`) a `cryptography.hazmat`, verificando además rechazo ante alteración de mensajes/firmas/cifrados y puntos ANSI X9.62 inválidos.

## Ejecución local y CLI

Python **3.12+** con entorno virtual aislado `.venv` (`cryptography`, `matplotlib`, `numpy`, `nbformat`, `nbclient`) y `pdflatex` (MiKTeX). Desde la carpeta del laboratorio:

```powershell
.\.venv\Scripts\python.exe python\ejercicios_resueltos.py
.\.venv\Scripts\python.exe python\test_public_key_lab.py -v
.\.venv\Scripts\python.exe python\experiments.py
.\.venv\Scripts\python.exe python\verify_results.py
.\.venv\Scripts\python.exe python\build_notebook.py --execute
.\.venv\Scripts\python.exe latex\compilar.py
```

Uso rápido de la CLI:

```powershell
.\.venv\Scripts\python.exe python\cli.py rsa -p 11 -q 17 -e 7 -m 42
.\.venv\Scripts\python.exe python\cli.py ecc -a 2 -b 2 -p 17 --x 5 --y 1 -k 13
.\.venv\Scripts\python.exe python\cli.py slides-ecdsa
.\.venv\Scripts\python.exe python\cli.py modern-rsa --tamper
.\.venv\Scripts\python.exe python\cli.py modern-ecc --tamper
```

Para usar el cuaderno en Google Colab o Jupyter, abra **solo** `colab/grupo 5 guia 10.ipynb` y ejecute todas las celdas en orden (`53` celdas en total): no usa `%%writefile`, `pip` ni archivos externos; todas las tablas HTML (con alto contraste en modo claro y oscuro), los `6` gráficos SVG y el ZIP descargable se generan en memoria.

## Distribución equitativa por integrante y ramas Git (61 archivos, 0 solapamientos)

Para permitir que cualquier integrante suba su avance e integre pull requests en cualquier orden sin conflictos de fusión (*merge conflicts*), los `61` archivos entregables se dividieron de manera estrictamente disjunta y proporcional (`15 / 15 / 15 / 16` archivos):

| N.° | Integrante | Código | Rama Git | Archivos | Responsabilidad asignada |
| :---: | :--- | :---: | :--- | :---: | :--- |
| 1 | **Choquenaira Quispe, Noe Franklin** | 133962 | `ramaFranki` | **15** | `.gitignore`, `requirements.txt`, `Guia 10.pdf`, `public_key_lab.py`, `modern_crypto.py`, `cli.py`, `ejercicios_resueltos.py`, `AREA_DE_REVISION.md`, `compilar_informe.bat`, portada y secciones `01`, `03`, `02_resuelto_1_generado`, más `fig_didactica_13p.png` y `fig1` en `latex/figuras/`. |
| 2 | **Porroa Sivana, Yeni Ruth** | 120893 | `ramaYeni` | **15** | `visualize.py`, `test_public_key_lab.py` (15 pruebas), `python/figures/` didácticas (`13P` y `ECDSA`), `02_ejercicios_resueltos.tex`, `02_resuelto_2/3_generado.tex`, tablas ECC (`04_tab_ecc_*`, `04_tab_traza_ecdsa`), `05_preguntas_analisis.tex`, `latex/figuras/` (`ECDSA` y `fig2`), `latex/compilar.bat` y `modo_en_vivo.bat`. |
| 3 | **Quispe Rimachi, Romario** | 164257 | `RamaRomario` | **15** | `experiments.py`, los `7` datasets CSV en `python/results/`, las `4` figuras experimentales (`fig1`–`fig4`) en `python/figures/`, `verify_results.py`, `04_propuesto_experimentos.tex` y `04_tab_rsa_educativo.tex`. |
| 4 | **Yaranga Achahui, Aldo** | 103179 | `ramaAldo` | **16** | `render_report.py`, `build_notebook.py`, `colab/grupo 5 guia 10.ipynb` (53 celdas), tablas modernas y análisis dinámico (`04_tab_comparacion_moderna`, `04_tab_tamanos_serializados`, `04_analisis_dinamico`), compiladores (`compilar.py`, `watch_live.py`, `iniciar_modo_en_vivo.bat`), `escudo.png`, `fig3`/`fig4` en `latex/figuras/`, `main.tex`, `main.pdf` (21 págs.), `06_conclusiones.tex` (295 palabras) y `README.md` (local y raíz del repo). |
