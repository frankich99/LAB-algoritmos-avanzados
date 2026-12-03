# Áreas de Revisión por Integrante — Laboratorio 10

**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**

Partición balanceada y estrictamente disjunta de los `61` archivos del proyecto (`15 / 15 / 15 / 16`) para permitir integración en cualquier orden sobre `https://github.com/frankich99/LAB-algoritmos-avanzados` sin conflictos de fusión.

---

## 1. Franki — Biblioteca Central (`public_key_lab`, `modern_crypto`), CLI y Marco Teórico (15 archivos)
* **Usuario Git:** `frankich99 <13962@unsaac.edu.pe>`
* **Rama:** `ramaFranki`
* **Archivos asignados (15):**
  * Base y guía: `.gitignore`, `requirements.txt`, `Guia 10.pdf`, `AREA_DE_REVISION.md`, `compilar_informe.bat`.
  * Código fuente: `python/public_key_lab.py`, `python/modern_crypto.py`, `python/cli.py`, `python/ejercicios_resueltos.py`.
  * Informe LaTeX: `latex/secciones/00_portada.tex`, `latex/secciones/01_trabajo_preparatorio.tex`, `latex/secciones/02_resuelto_1_generado.tex`, `latex/secciones/03_propuesto_biblioteca_cripto.tex`, `latex/figuras/fig_didactica_13p.png`, `latex/figuras/fig1_rsa_directo_vs_crt.png`.
* **Comprobación sugerida:**
  ```powershell
  .\.venv\Scripts\python.exe python\ejercicios_resueltos.py
  .\.venv\Scripts\python.exe python\cli.py slides-ecdsa
  .\.venv\Scripts\python.exe python\cli.py modern-ecc --tamper
  ```

---

## 2. Yeni — Visualizaciones Didácticas, Pruebas `unittest` y Preguntas de Análisis (15 archivos)
* **Usuario Git:** `Yeni Porroa <120893@unsaac.edu.pe>`
* **Rama:** `ramaYeni`
* **Archivos asignados (15):**
  * Código y pruebas: `python/visualize.py`, `python/test_public_key_lab.py` (15 pruebas cubriendo las 10 propiedades, 12 casos mínimos y CLI).
  * Figuras didácticas y del informe: `python/figures/fig_didactica_13p.png`, `python/figures/fig_didactica_curvas_ecdsa.png`, `latex/figuras/fig_didactica_curvas_ecdsa.png`, `latex/figuras/fig2_ecc_escalar_vs_bits.png`.
  * Informe LaTeX y scripts auxiliares: `latex/secciones/02_ejercicios_resueltos.tex`, `latex/secciones/02_resuelto_2_generado.tex`, `latex/secciones/02_resuelto_3_generado.tex`, `latex/secciones/04_tab_ecc_curvas.tex`, `latex/secciones/04_tab_traza_ecdsa.tex`, `latex/secciones/04_tab_ecc_bits.tex`, `latex/secciones/05_preguntas_analisis.tex`, `latex/compilar.bat`, `modo_en_vivo.bat`.
* **Comprobación sugerida:**
  ```powershell
  .\.venv\Scripts\python.exe python\test_public_key_lab.py -v
  ```

---

## 3. Romario — Campaña Experimental (Nivel A y B), CSV, Figuras y Auditoría (15 archivos)
* **Usuario Git:** `RomarioLABSmit <studygroupdelcolegiolauni@gmail.com>`
* **Rama:** `RamaRomario`
* **Archivos asignados (15):**
  * Código experimental y auditoría: `python/experiments.py` (30 repeticiones con `perf_counter_ns` y `tracemalloc`), `python/verify_results.py`.
  * Datasets CSV (`7` archivos): `python/results/entorno_ejecucion.csv`, `rsa_educativo_parametros.csv`, `ecc_curvas_ordenes.csv`, `ecc_traza_13p_y_ecdsa.csv`, `ecc_escalar_vs_bits.csv`, `comparacion_moderna.csv`, `tamanos_serializados.csv`.
  * Gráficos experimentales (`4` archivos a 300 dpi): `python/figures/fig1_rsa_directo_vs_crt.png`, `fig2_ecc_escalar_vs_bits.png`, `fig3_tiempos_modernos_rsa_vs_ecc.png`, `fig4_tamanos_serializados.png`.
  * Informe LaTeX: `latex/secciones/04_propuesto_experimentos.tex`, `latex/secciones/04_tab_rsa_educativo.tex`.
* **Comprobación sugerida:**
  ```powershell
  .\.venv\Scripts\python.exe python\experiments.py
  .\.venv\Scripts\python.exe python\verify_results.py
  ```

---

## 4. Aldo — Cuaderno Colab Autónomo, Generador LaTeX APA 7, Compilación y Documentación (16 archivos)
* **Usuario Git:** `Aldo Yaranga <103179@unsaac.edu.pe>`
* **Rama:** `ramaAldo`
* **Archivos asignados (16 en la carpeta del laboratorio + `README.md` raíz del repo):**
  * Código generador y Colab: `python/render_report.py`, `python/build_notebook.py`, `colab/grupo 5 guia 10.ipynb` (`53` celdas pre-ejecutadas).
  * Informe LaTeX y utilidades: `latex/main.tex`, `latex/main.pdf` (21 págs.), `latex/compilar.py`, `latex/watch_live.py`, `latex/iniciar_modo_en_vivo.bat`, `latex/figuras/escudo.png`, `latex/figuras/fig3_tiempos_modernos_rsa_vs_ecc.png`, `latex/figuras/fig4_tamanos_serializados.png`.
  * Secciones dinámicas, conclusiones y README: `latex/secciones/04_tab_comparacion_moderna.tex`, `latex/secciones/04_tab_tamanos_serializados.tex`, `latex/secciones/04_analisis_dinamico.tex`, `latex/secciones/06_conclusiones.tex` (295 palabras), `README.md`.
* **Comprobación sugerida:**
  ```powershell
  .\.venv\Scripts\python.exe python\build_notebook.py --execute
  .\.venv\Scripts\python.exe latex\compilar.py
  ```
