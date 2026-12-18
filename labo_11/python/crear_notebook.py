"""Construye y ejecuta el cuaderno autónomo colab/grupo 5 guia 11.ipynb.

Cada gráfica se renderiza como figura INDIVIDUAL (una sola gráfica por imagen),
con dimensiones amplias y alta resolución, replicando el formato del informe.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "python" / "resultados"
FIG_DIR = ROOT / "python" / "figuras"
LATEX_SEC = ROOT / "latex" / "secciones"
COLAB_DIR = ROOT / "colab"
OUT_NB = COLAB_DIR / "grupo 5 guia 11.ipynb"


def clean_latex_to_md(tex: str) -> str:
    lines = [re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex.splitlines()]
    s = "\n".join(lines).replace(r"<-{}-", "<--")
    s = re.sub(r"\\section\{[^}]*\}", "", s)
    s = re.sub(r"\\begin\{enumerate\}|\\end\{enumerate\}", "", s)
    s = re.sub(r"\\textbf\{([^}]*)\}", r"**\1**", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"*\1*", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", s)
    s = s.replace(r"\_", "_").replace(r"\%", "%").replace(r"\{", "{").replace(r"\}", "}")
    s = s.replace("~", " ").replace("\\\\", "\n")
    s = re.sub(r"\\item\s+", "\n1. ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def embed_png_markdown(png_path: Path, alt: str, caption: str) -> str:
    b64 = base64.b64encode(png_path.read_bytes()).decode("ascii")
    return (
        f'<figure style="text-align:center; margin:14px 0;">\n'
        f'  <img src="data:image/png;base64,{b64}" alt="{alt}" style="max-width:92%; border:1px solid #cbd5e1; border-radius:6px;" />\n'
        f'  <figcaption style="font-size:0.92em; color:#475569; margin-top:6px;">{caption}</figcaption>\n'
        f'</figure>'
    )


def build_notebook() -> nbformat.NotebookNode:
    resumen = json.loads((RESULTS_DIR / "resumen_completo.json").read_text(encoding="utf-8"))
    zkp_code = (ROOT / "python" / "zkp_lab.py").read_text(encoding="utf-8")
    cuadrado_src = (ROOT / "circuitos" / "cuadrado.circom").read_text(encoding="utf-8").strip()
    diferentes_src = (ROOT / "circuitos" / "diferentes.circom").read_text(encoding="utf-8").strip()

    preguntas_md = clean_latex_to_md((LATEX_SEC / "05_preguntas_analisis.tex").read_text(encoding="utf-8"))
    conclusiones_md = clean_latex_to_md((LATEX_SEC / "06_conclusiones.tex").read_text(encoding="utf-8"))

    # Convertir enumeración limpia 1..12 en preguntas
    idx = 0
    def _renumber(_m: re.Match[str]) -> str:
        nonlocal idx
        idx += 1
        return f"\n**{idx}.** "

    preguntas_md = re.sub(r"\n1\.\s+", _renumber, "\n" + preguntas_md).strip()

    cells = []

    # Portada e índice
    cells.append(
        new_markdown_cell(
            """# Guía de Laboratorio N.º 11 — ZKP, circuitos aritméticos, R1CS, QAP, Groth16 y Circom

**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**  
**Docente:** Ing. Héctor Eduardo Ugarte Rojas  
**Integrantes:** Choquenaira Quispe, Noe Franklin (`133962`) · Porroa Sivana, Yeni Ruth (`120893`) · Quispe Rimachi, Romario (`164257`) · Yaranga Achahui, Aldo (`103179`)

> Este cuaderno es **100 % autónomo en memoria** (no requiere instalar paquetes ni subir archivos externos en Google Colab). Cada gráfica se muestra como una **imagen individual** en alta resolución para facilitar su lectura.

### Índice de navegación
1. [Utilidades de visualización y funciones mínimas (`zkp_lab`)](#sec-1)
2. [Resuelto 1 y 2: R1CS ($y = x^2 + x + 5$) e intuición de QAP ($Z(t)$)](#sec-2)
3. [Resuelto 3 y Propuesto 1: Circuitos Circom (`cuadrado.circom` y `diferentes.circom`)](#sec-3)
4. [Propuesto 2: Resultados reales Groth16, pruebas negativas y mediciones](#sec-4)
5. [Preguntas de análisis (1 a 12)](#sec-5)
6. [Conclusiones grupales](#sec-6)
"""
        )
    )

    # Sección 1: Helpers + zkp_lab
    cells.append(new_markdown_cell('<a id="sec-1"></a>\n## 1. Utilidades de visualización y funciones mínimas (`zkp_lab`)'))
    cells.append(
        new_code_cell(
            """from IPython.display import HTML, display
import matplotlib.pyplot as plt
import numpy as np
import unittest

plt.rcParams.update({
    "figure.dpi": 160,
    "savefig.dpi": 220,
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.edgecolor": "#334155",
    "figure.facecolor": "white",
    "axes.facecolor": "#fcfdff",
})

def show_table(title, headers, rows):
    th = "".join(f"<th style='padding:8px 10px;text-align:left;background:#1e293b;color:#ffffff;border:1px solid #334155;'>{h}</th>" for h in headers)
    body = []
    for i, r in enumerate(rows):
        bg = "#ffffff" if i % 2 == 0 else "#f8fafc"
        tds = "".join(f"<td style='padding:7px 10px;color:#0f172a;border:1px solid #cbd5e1;'>{v}</td>" for v in r)
        body.append(f"<tr style='background:{bg};'>{tds}</tr>")
    html = (
        f"<div style='margin:10px 0 16px 0;'>"
        f"<div style='font-weight:700;color:#0f172a;background:#e2e8f0;padding:6px 10px;border-radius:6px 6px 0 0;'>{title}</div>"
        f"<table style='border-collapse:collapse;width:100%;font-size:13px;background:#ffffff;'>"
        f"<thead><tr>{th}</tr></thead><tbody>{''.join(body)}</tbody></table></div>"
    )
    display(HTML(html))
"""
        )
    )
    cells.append(new_code_cell(zkp_code.strip()))

    # Pruebas unitarias
    cells.append(
        new_code_cell(
            """class TestZkpLab(unittest.TestCase):
    def test_evaluate_witness_fixed_order(self):
        self.assertEqual(evaluate_witness(3, 17), [1, 3, 9, 17])

    def test_r1cs_valid_witness(self):
        A, B, C = build_r1cs_example()
        self.assertEqual(verify_r1cs(A, B, C, [1, 3, 9, 17], 101), [True, True])

    def test_r1cs_invalid_first_row(self):
        A, B, C = build_r1cs_example()
        self.assertEqual(verify_r1cs(A, B, C, [1, 3, 8, 16], 101), [False, True])

    def test_r1cs_invalid_second_row(self):
        A, B, C = build_r1cs_example()
        self.assertEqual(verify_r1cs(A, B, C, [1, 4, 16, 17], 101), [True, False])

    def test_target_polynomial_and_evaluations(self):
        Z = target_polynomial([1, 2], 101)
        self.assertEqual(Z, [2, 98, 1])
        self.assertEqual([evaluate_polynomial(Z, t, 101) for t in (1, 2, 3)], [0, 0, 2])

    def test_qap_divisibility_intuition(self):
        Z = target_polynomial([1, 2], 101)
        H = [5, 7]
        F = poly_mul(H, Z, 101)
        self.assertEqual(evaluate_polynomial(F, 1, 101), 0)
        self.assertEqual(evaluate_polynomial(F, 2, 101), 0)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestZkpLab)
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful()
"""
        )
    )

    # Sección 2: Resuelto 1 y 2 + Gráfica individual 1
    cells.append(new_markdown_cell('<a id="sec-2"></a>\n## 2. Resuelto 1 y 2: Matrices R1CS e intuición de QAP'))
    cells.append(
        new_code_cell(
            """A, B, C = build_r1cs_example()
p = 101
casos = [
    ("Válido (x=3, v1=9, y=17)", [1, 3, 9, 17]),
    ("Inválido en fila 0 (v1=8 != 9)", [1, 3, 8, 16]),
    ("Inválido en fila 1 (25 != 17)", [1, 4, 16, 17]),
]
filas_r1cs = []
for desc, w in casos:
    res = verify_r1cs(A, B, C, w, p)
    filas_r1cs.append([desc, str(w), str(res[0]), str(res[1]), "VÁLIDO" if all(res) else "INVÁLIDO"])

show_table("Verificación R1CS de y = x² + x + 5 (mod 101)", ["Caso", "Witness w = [1, x, v1, y]", "Fila 0 (x·x=v1)", "Fila 1 ((v1+x+5)·1=y)", "Estado"], filas_r1cs)

Z = target_polynomial([1, 2], p)
filas_qap = [[t, (t-1)*(t-2), evaluate_polynomial(Z, t, p), "Sí (raíz)" if evaluate_polynomial(Z, t, p) == 0 else "No"] for t in (1, 2, 3)]
show_table(f"Polinomio objetivo Z(t) mod 101 = {Z}", ["t", "Z(t) entero", "Z(t) mod 101", "¿Es raíz?"], filas_qap)
"""
        )
    )
    cells.append(
        new_code_cell(
            r"""# Figura individual 1: Polinomio objetivo Z(t) = (t-1)(t-2)
fig, ax = plt.subplots(figsize=(7.6, 4.4))
t_cont = np.linspace(0.2, 3.55, 300)
ax.axhline(0, color="#64748b", linewidth=1.0, linestyle="--")
ax.plot(t_cont, (t_cont - 1.0) * (t_cont - 2.0), color="#1d4ed8", linewidth=2.4, label=r"$Z(t) = (t-1)(t-2) = t^2 - 3t + 2$")

for t, z, col, lbl, (dx, dy) in [
    (1, 0, "#059669", r"$t=1 \Rightarrow Z(1)=0$ (raíz)", (-18, 20)),
    (2, 0, "#059669", r"$t=2 \Rightarrow Z(2)=0$ (raíz)", (14, -26)),
    (3, 2, "#dc2626", r"$t=3 \Rightarrow Z(3)=2 \equiv 2\ (\mathrm{mod}\ 101)$", (-188, 12)),
]:
    ax.scatter([t], [z], color=col, s=75, zorder=5, edgecolors="white", linewidths=1.2)
    ax.annotate(lbl, xy=(t, z), xytext=(dx, dy), textcoords="offset points", fontsize=9.5, fontweight="bold", color=col, arrowprops=dict(arrowstyle="->", color=col, lw=1.05))

ax.set_title(r"Polinomio objetivo $Z(t) = (t-1)(t-2)$ en puntos de restricción", pad=10)
ax.set_xlabel("Punto de evaluación t")
ax.set_ylabel("Valor Z(t)")
ax.set_xlim(0.2, 3.6)
ax.set_ylim(-0.65, 3.4)
ax.grid(True, linestyle=":", alpha=0.55)
ax.legend(loc="upper left")
plt.tight_layout()
plt.show()
"""
        )
    )

    # Sección 3: Circom + capturas individuales de zkREPL si existen
    sec3_md = (
        '<a id="sec-3"></a>\n'
        "## 3. Resuelto 3 y Propuesto 1: Circuitos Circom (`cuadrado.circom` y `diferentes.circom`)\n\n"
        "### Código de `cuadrado.circom`\n"
        f"```circom\n{cuadrado_src}\n```\n\n"
        "### Código de `diferentes.circom`\n"
        f"```circom\n{diferentes_src}\n```\n\n"
        "- **Visibilidad en `cuadrado.circom`:** `x` es entrada privada; `y` es salida pública.\n"
        "- **Visibilidad en `diferentes.circom`:** `a` y `b` son entradas privadas; `delta` es señal intermedia privada; `resultado` es salida pública (no se declara en `public [...]`).\n"
    )
    cells.append(new_markdown_cell(sec3_md))

    # Incrustar capturas individuales de zkREPL si fueron generadas
    zk_cuad = FIG_DIR / "fig4_zkrepl_cuadrado.png"
    zk_dif = FIG_DIR / "fig5_zkrepl_diferentes.png"
    if zk_cuad.exists():
        cells.append(
            new_markdown_cell(
                "### Evidencia individual en zkREPL — `cuadrado.circom`\n\n"
                + embed_png_markdown(
                    zk_cuad,
                    "zkREPL cuadrado.circom",
                    "Figura: Captura individual de cuadrado.circom ejecutado en zkREPL con entrada x = 3 y salida pública y = 9.",
                )
            )
        )
    if zk_dif.exists():
        cells.append(
            new_markdown_cell(
                "### Evidencia individual en zkREPL — `diferentes.circom`\n\n"
                + embed_png_markdown(
                    zk_dif,
                    "zkREPL diferentes.circom",
                    "Figura: Captura individual de diferentes.circom ejecutado en zkREPL con entradas privadas a = 1, b = 0 y salida pública resultado = 1.",
                )
            )
        )

    cuad_json = json.dumps(resumen["cuadrado"]["pruebas"], ensure_ascii=False)
    dif_json = json.dumps(resumen["diferentes"]["pruebas"], ensure_ascii=False)
    cells.append(
        new_code_cell(
            f"""# Verificación en memoria de las restricciones de diferentes.circom y resultados compilados con Circom 2.2.3
def comprobar_restricciones_diferentes(a, b):
    if a * (a - 1) != 0:
        return False, "Falla restricción de bit a(a-1)=0"
    if b * (b - 1) != 0:
        return False, "Falla restricción de bit b(b-1)=0"
    delta = a - b
    resultado = delta * delta
    if resultado != 1:
        return False, f"Falla restricción resultado===1 (obtenido {{resultado}})"
    return True, "PASA (resultado = 1)"

cuad_reales = {cuad_json}
show_table(
    "Resultados compilados con Circom 2.2.3 — cuadrado.circom (3 wires, 1 restricción)",
    ["Entrada x", "Salida pública y", "Vector witness [1, y, x]", "Estado"],
    [[r["entrada_x"], r["salida_publica_y"], r["witness_vector"], r["estado"]] for r in cuad_reales],
)

dif_reales = {dif_json}
filas_dif = []
for r in dif_reales:
    ok_sim, msg_sim = comprobar_restricciones_diferentes(int(r["a"]), int(r["b"]))
    assert ("PASA" if ok_sim else "FALLA") == r["resultado_obtenido"]
    filas_dif.append([f"({{r['a']}}, {{r['b']}})", r["resultado_obtenido"], r["salida_publica"], r["motivo"], r["detalle_error"]])

show_table(
    "Cinco pruebas de diferentes.circom (5 wires, 5 restricciones R1CS en bn-128)",
    ["Entrada (a, b)", "Estado", "Salida pública", "Diagnóstico", "Error Circom"],
    filas_dif,
)
"""
        )
    )

    # Sección 4: Groth16 + 2 gráficas INDIVIDUALES separadas
    cells.append(
        new_markdown_cell(
            '<a id="sec-4"></a>\n'
            "## 4. Propuesto 2: Resultados reales Groth16, pruebas negativas y mediciones\n\n"
            "> Los registros de tablas y tiempos corresponden a la ejecución local real con Circom 2.2.3, `snarkjs` y `circuitos/pot.ptau` ($n = 5$ repeticiones por etapa repetible, reportando la mediana)."
        )
    )

    g16_pruebas_json = json.dumps(resumen["groth16"]["pruebas"], ensure_ascii=False)
    tiempos_json = json.dumps(resumen["groth16"]["tiempos"], ensure_ascii=False)
    artefactos_json = json.dumps(resumen["groth16"]["artefactos"], ensure_ascii=False)
    entorno_json = json.dumps(resumen["entorno"], ensure_ascii=False)

    cells.append(
        new_code_cell(
            f"""entorno = {entorno_json}
show_table("Entorno experimental registrado", ["Componente", "Versión / Especificación"], [[r["componente"], r["version"]] for r in entorno])

g16_pruebas = {g16_pruebas_json}
show_table(
    "Pruebas obligatorias de verificación Groth16 (válida, 2 negativas y witnesses inválidos)",
    ["Prueba", "Código", "Resultado", "Salida snarkjs / node"],
    [[r["prueba"], r["codigo_salida"], r["resultado"], r["salida_snarkjs"]] for r in g16_pruebas],
)

artefactos = {artefactos_json}
show_table(
    "Artefactos generados para diferentes.circom y sus tamaños",
    ["Archivo", "Bytes", "KiB", "Función"],
    [[r["archivo"], f"{{r['bytes']:,}}", f"{{r['kib']:.3f}}", r["rol"]] for r in artefactos],
)

tiempos = {tiempos_json}
show_table(
    "Tiempos medidos con measure_command (n = 5 repeticiones, mediana en ms)",
    ["Etapa", "Reps", "Mínimo (ms)", "Mediana (ms)", "Máximo (ms)"],
    [[r["etapa"], r["repeticiones"], f"{{r['min_ms']:.2f}}", f"{{r['mediana_ms']:.2f}}", f"{{r['max_ms']:.2f}}"] for r in tiempos],
)
"""
        )
    )

    # Gráfica individual 2: Tiempos
    cells.append(
        new_code_cell(
            """# Figura individual 2: Tiempos medianos por etapa (una sola gráfica por figura)
etapas = [
    r["etapa"]
    .replace(" (circom)", "\\n(circom)")
    .replace(" (node/wasm)", "\\n(node/wasm)")
    .replace(" (groth16 prove)", "\\n(groth16 prove)")
    .replace(" (groth16 verify)", "\\n(groth16 verify)")
    for r in tiempos
]
medianas = [float(r["mediana_ms"]) for r in tiempos]
mins = [float(r["min_ms"]) for r in tiempos]
maxs = [float(r["max_ms"]) for r in tiempos]

fig, ax = plt.subplots(figsize=(8.0, 4.4))
y_pos = np.arange(len(etapas))
bars = ax.barh(
    y_pos,
    medianas,
    xerr=[[m - lo for m, lo in zip(medianas, mins)], [hi - m for m, hi in zip(medianas, maxs)]],
    color=["#0284c7", "#0d9488", "#2563eb", "#7c3aed"],
    edgecolor="#0f172a",
    linewidth=0.7,
    height=0.54,
    capsize=4,
    ecolor="#334155",
)
ax.set_yticks(y_pos)
ax.set_yticklabels(etapas)
ax.invert_yaxis()
xmax = max(maxs) * 1.50
ax.set_xlim(0, xmax)
for bar, med, lo, hi in zip(bars, medianas, mins, maxs):
    ax.text(hi + xmax * 0.018, bar.get_y() + bar.get_height() / 2, f"{med:.1f} ms  [{lo:.1f}–{hi:.1f}]", va="center", ha="left", fontsize=9.3, fontweight="bold")
ax.set_title("Tiempos medianos por etapa en diferentes.circom (n = 5 repeticiones)", pad=10)
ax.set_xlabel("Tiempo transcurrido (ms)")
ax.grid(axis="x", linestyle=":", alpha=0.55)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.show()
"""
        )
    )

    # Gráfica individual 3: Tamaños
    cells.append(
        new_code_cell(
            """# Figura individual 3: Tamaños de artefactos en escala logarítmica (una sola gráfica por figura)
nombres = [r["archivo"] for r in artefactos]
sizes = [int(r["bytes"]) for r in artefactos]

fig, ax = plt.subplots(figsize=(8.0, 4.4))
y_pos = np.arange(len(nombres))
bars = ax.barh(
    y_pos,
    sizes,
    color=["#475569", "#0f766e", "#b45309", "#1d4ed8", "#15803d", "#6d28d9"],
    edgecolor="#0f172a",
    linewidth=0.7,
    height=0.56,
)
ax.set_yticks(y_pos)
ax.set_yticklabels(nombres)
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xlim(1, max(sizes) * 18)
for bar, sz in zip(bars, sizes):
    lbl = f"{sz:,} B ({sz/1024:.2f} KiB)" if sz >= 1024 else f"{sz} B"
    ax.text(sz * 1.18, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha="left", fontsize=9.3, fontweight="bold")
ax.set_title("Tamaño de artefactos en diferentes.circom (escala logarítmica)", pad=10)
ax.set_xlabel("Tamaño del archivo en bytes (escala log10)")
ax.grid(axis="x", which="both", linestyle=":", alpha=0.5)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.show()
"""
        )
    )

    # Sección 5: Preguntas de análisis
    cells.append(new_markdown_cell(f'<a id="sec-5"></a>\n## 5. Preguntas de análisis\n\n{preguntas_md}'))

    # Sección 6: Conclusiones
    cells.append(new_markdown_cell(f'<a id="sec-6"></a>\n## 6. Conclusiones grupales\n\n{conclusiones_md}'))

    nb = new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
    )
    return nb


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Ejecutar todas las celdas con nbclient")
    args = parser.parse_args()

    COLAB_DIR.mkdir(parents=True, exist_ok=True)
    nb = build_notebook()
    if args.execute:
        from nbclient import NotebookClient

        client = NotebookClient(nb, timeout=180, kernel_name="python3")
        client.execute()

    nbformat.write(nb, OUT_NB)
    print(f"[OK] Cuaderno generado: {OUT_NB} ({OUT_NB.stat().st_size / 1024:.1f} KiB)")


if __name__ == "__main__":
    main()
