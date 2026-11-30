# Laboratorio 09: algoritmos de compresión sin pérdida

**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**  
Docente: Ing. Héctor Eduardo Ugarte Rojas  
Integrantes: Choquenaira Quispe, Noe Franklin (133962); Porroa Sivana, Yeni Ruth (120893); Quispe Rimachi, Romario (164257); Yaranga Achahui, Aldo (103179).

Guía oficial: [`Guia 09.pdf`](Guia%2009.pdf). La entrega integra código modular, CLI y experimentos (`python/`), informe APA 7 en LaTeX (`latex/`) y un único cuaderno autónomo ejecutable (`colab/`).

## Estructura

```text
lab_09/
├── Guia 09.pdf
├── README.md / AREA_DE_REVISION.md / .gitignore
├── compilar_informe.bat / modo_en_vivo.bat
├── python/
│   ├── compression.py               interfaz Compressor, Huffman canónico, RLE y LZ77 (CMP9)
│   ├── cli.py                       CLI: compress, decompress, roundtrip (SHA-256) e inspect
│   ├── ejercicios_resueltos.py      tres ejercicios de la sección 8 de la guía
│   ├── case_generator.py            corpus determinista de 9 archivos y PNG zlib (CC0)
│   ├── test_compression.py          24 pruebas unittest (cubre los 14 casos mínimos)
│   ├── visualize.py                 visualizaciones obligatorias paso a paso (Huffman y LZ77)
│   ├── experiments.py               mediciones en núcleo (10 rep.), E2E disco, CSV y PNG
│   ├── verify_results.py            auditoría estricta de 7 CSV y 6 PNG
│   ├── render_report.py             generador unificado de código, salidas y tablas LaTeX
│   ├── build_notebook.py            constructor y ejecutor inline del cuaderno Colab
│   ├── datasets/                    9 archivos de prueba + PROCEDENCIA_Y_LICENCIAS.md
│   ├── results/                     7 datasets CSV auditables
│   └── figures/                     6 gráficos PNG (2 didácticos + 4 experimentales)
├── latex/
│   ├── main.tex / main.pdf          informe modular APA 7 y PDF compilado
│   ├── compilar.py / compilar.bat
│   ├── watch_live.py / iniciar_modo_en_vivo.bat
│   ├── figuras/                     escudo y las 6 figuras PNG sincronizadas
│   └── secciones/                   portada, marco teórico, 3 resueltos, 2 propuestos,
│                                    10 preguntas de análisis y conclusiones (250–350 palabras)
└── colab/
    └── grupo 5 guia 09.ipynb        único cuaderno autónomo inline (tablas HTML y SVG)
```

## Especificación del formato binario `CMP9` (versión 1)

Todos los compresores heredan de `Compressor` (`compress`, `decompress`, `stats`) y producen flujos autodescriptivos:

1. **Encabezado fijo (`6 B`, `struct >4sBB`):** `magic = b"CMP9"`, `version = 1`, `alg_id` (`1` = Huffman canónico, `2` = RLE, `3` = LZ77).
2. **Metadatos específicos:**
   - **Huffman (`11 + 2k B`):** `original_size (>Q)`, `padding_bits (B, 0..7)`, `symbol_count (>H)` y `k` pares `(symbol, bit_length) (>BB)` ordenados por `(longitud, símbolo)`. Valida suma de Kraft (`= 1` para `k >= 2`, longitud `1` para `k = 1`) y limpieza de bits de relleno.
   - **RLE (`12 B`):** `original_size (>Q)` y `num_runs (>I)`. Cuerpo: `num_runs` corridas `>BH` (1 byte de símbolo y 2 bytes sin signo, máximo `65535` por token).
   - **LZ77 (`16 B`):** `original_size (>Q)`, `window_size (>H = 4096)`, `min_match (B = 3)`, `max_match (B = 18)` y `token_count (>I)`. Cuerpo: grupos de 1 byte de banderas (hasta 8 tokens) con literales de 1 byte o referencias empaquetadas de 2 bytes (`>H`: 12 bits `offset - 1` y 4 bits `length - min_match`). Política voraz con desempate hacia el menor `offset` (ocurrencia más reciente).

## Ejecución local y CLI

Python **3.11+** (`matplotlib` para PNG locales, `nbformat`/`nbclient` para regenerar el notebook y `pdflatex` para el informe). Desde `lab_09`:

```powershell
python python/ejercicios_resueltos.py
python python/test_compression.py
python python/experiments.py
python python/verify_results.py
python python/build_notebook.py --execute
python latex/compilar.py
```

Uso de la CLI con verificación automática de ida y vuelta (SHA-256):

```powershell
python python/cli.py compress --alg lz77 -i python/datasets/05_texto_espanol.txt -o salida.cmp9
python python/cli.py inspect -i salida.cmp9
python python/cli.py decompress -i salida.cmp9 -o reconstruido.txt
python python/cli.py roundtrip --alg huffman -i python/datasets/05_texto_espanol.txt
```

Para usar el cuaderno, abra **solo** `colab/grupo 5 guia 09.ipynb` en Google Colab o Jupyter y ejecute todas las celdas en orden: no usa `%%writefile`, `pip` ni archivos externos; todas las tablas HTML, gráficos SVG (incluidas las visualizaciones didácticas) y el ZIP descargable se generan en memoria.

## Distribución del trabajo por integrante y ramas Git

| N.° | Integrante | Código | Rama Git | Módulo asignado | Archivos principales |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 1 | **Choquenaira Quispe, Noe Franklin** | 133962 | `lab09/franki-biblioteca` (`ramaFranki`) | **Biblioteca Central `CMP9` y CLI** | `python/compression.py` (`Compressor`, Huffman canónico, RLE, LZ77), `python/cli.py` y `python/ejercicios_resueltos.py`. |
| 2 | **Porroa Sivana, Yeni Ruth** | 120893 | `lab09/yeni-pruebas` (`ramaYeni`) | **Corpus Determinista y Pruebas Unitarias** | `python/case_generator.py`, `python/datasets/` (`PROCEDENCIA_Y_LICENCIAS.md`) y `python/test_compression.py` (24 pruebas). |
| 3 | **Quispe Rimachi, Romario** | 164257 | `lab09/romario-experimentos` (`RamaRomario`) | **Experimentos, Visualización y Auditoría** | `python/experiments.py` (núcleo + E2E disco + `tracemalloc`), `python/visualize.py`, `python/verify_results.py`, `results/` y `figures/`. |
| 4 | **Yaranga Achahui, Aldo** | 103179 | `lab09/aldo-informe-colab` (`ramaAldo`) | **Informe LaTeX APA 7 y Cuaderno Colab** | `python/render_report.py`, `python/build_notebook.py`, `latex/` (`main.pdf`) y `colab/grupo 5 guia 09.ipynb`. |
