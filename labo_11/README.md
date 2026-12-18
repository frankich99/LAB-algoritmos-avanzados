# Laboratorio N.º 11 — ZKP, circuitos aritméticos, R1CS, QAP, Groth16 y Circom

**Asignatura:** Algoritmos Avanzados (UNSAAC — 2026-II)  
**Docente:** Ing. Héctor Eduardo Ugarte Rojas  
**Equipo:** Grupo 5 (Choquenaira Quispe, Noe Franklin; Porroa Sivana, Yeni Ruth; Quispe Rimachi, Romario; Yaranga Achahui, Aldo)  
**Repositorio Git de laboratorios:** <https://github.com/frankich99/LAB-algoritmos-avanzados>

> **Advertencia pedagógica:** Los ejemplos de este repositorio ($p = 101$, $y = x^2 + x + 5$, `diferentes.circom` y las claves generadas a partir de `circuitos/pot.ptau`) son estrictamente educativos y **no** deben emplearse para seguridad real. No se almacena ningún secreto de producción en el repositorio.

## Estructura del repositorio

```text
labo_11/
├── python/         # R1CS, QAP, pruebas unitarias, orquestador Groth16, figuras individuales y generador LaTeX
├── circuitos/      # cuadrado.circom, diferentes.circom, pot.ptau, entradas JSON, script PowerShell y salida/
├── latex/          # Informe fuente (main.tex + secciones/) y ÚNICO PDF compilado (latex/main.pdf)
└── colab/          # Cuaderno ejecutable autónomo (grupo 5 guia 11.ipynb)
```

## Señales públicas y privadas

| Circuito | Señal | Visibilidad | Descripción |
|---|---|---|---|
| `circuitos/cuadrado.circom` | `x` | Entrada privada | Base conocida solo por el probador |
| `circuitos/cuadrado.circom` | `y` | Salida pública | Resultado $x^2$ (pública por ser salida de `main`) |
| `circuitos/diferentes.circom` | `a`, `b` | Entradas privadas | Bits privados que deben ser distintos |
| `circuitos/diferentes.circom` | `delta` | Señal intermedia privada | Diferencia $a - b$ |
| `circuitos/diferentes.circom` | `resultado` | Salida pública | Valor $(a-b)^2$ forzado a $1$ (visible en `public.json`) |

## Instrucciones de reproducción

1. **Dependencias:**
   - Python 3.12 (`.venv` + `requirements.txt`)
   - Node.js + `npm install` (`snarkjs`)
   - Circom 2 (`circom --version`)
   - MiKTeX / `pdflatex` para compilar el informe

2. **Pruebas unitarias de Python (R1CS y QAP):**
   ```powershell
   .\.venv\Scripts\python.exe python\pruebas_zkp.py
   ```

3. **Flujo completo Circom 2 + snarkjs + Groth16 + mediciones ($n = 5$ repeticiones):**
   ```powershell
   .\.venv\Scripts\python.exe python\experimentos.py
   .\.venv\Scripts\python.exe python\graficar.py
   ```
   También se puede ejecutar el flujo Circom/Groth16 directamente en PowerShell:
   ```powershell
   powershell -ExecutionPolicy Bypass -File circuitos\ejecutar_groth16.ps1
   ```

4. **Compilar el informe PDF único (`latex/main.pdf`) y validar entregables:**
   ```powershell
   .\.venv\Scripts\python.exe latex\compilar.py
   .\.venv\Scripts\python.exe python\verificar_resultados.py
   ```

## Distribución equitativa por integrante y ramas Git (91 archivos, 0 solapamientos)

Los `91` archivos entregables de `labo_11/` se dividieron de forma estrictamente disjunta (`23 / 23 / 23 / 22`) para que cualquier integrante pueda subir su rama y fusionar a `main` en cualquier orden sin conflictos de fusión (*merge conflicts*):

| N.º | Integrante | Código | Rama Git | Archivos | Responsabilidad asignada |
| :---: | :--- | :---: | :--- | :---: | :--- |
| 1 | **Choquenaira Quispe, Noe Franklin** | 133962 | `ramaFranki` | **23** | Configuración base (`.gitignore`, `Guia 11.pdf`, `requirements.txt`, `package*.json`, `AREA_DE_REVISION.md`, `compilar_informe.bat`), núcleo Python (`zkp_lab.py`, `ejercicios_resueltos.py`, resultados R1CS/QAP), `cuadrado.circom` + compilación y secciones `00`, `01`, `02_resuelto_1_generado`. |
| 2 | **Porroa Sivana, Yeni Ruth** | 120893 | `ramaYeni` | **23** | Pruebas unitarias (`pruebas_zkp.py`), `graficar.py`, figuras QAP y zkREPL, `diferentes.circom` + las 5 entradas JSON, witnesses de `cuadrado`, secciones `02`, `02_resuelto_2/3`, `03_propuesto_diferentes` y `05_preguntas_analisis`. |
| 3 | **Quispe Rimachi, Romario** | 164257 | `RamaRomario` | **23** | Flujo Groth16 completo (`pot.ptau`, `ejecutar_groth16.ps1`, `experimentos.py`, `verificar_resultados.py`), artefactos compilados y pruebas positivas/negativas de `diferentes.circom`, datasets CSV/JSON y sección `04_propuesto_groth16`. |
| 4 | **Yaranga Achahui, Aldo** | 103179 | `ramaAldo` | **22** | Generador LaTeX (`generar_reporte.py`), cuaderno Colab (`crear_notebook.py`, `colab/grupo 5 guia 11.ipynb`), figuras experimentales, compiladores LaTeX, tablas `04_tab_*`, `escudo.png`, `main.tex`, `main.pdf` (15 págs.), `06_conclusiones.tex` y `README.md`. |

