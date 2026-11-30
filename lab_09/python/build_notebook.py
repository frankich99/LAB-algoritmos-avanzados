"""Genera y ejecuta el cuaderno autónomo de la Guía 09 separado por ejercicio y módulo.

Cada bloque lleva su título explicativo encima, su código acotado y su salida o
gráfico inmediatamente debajo, sin %%writefile ni dependencias externas.

Uso:
    python python/build_notebook.py            # genera el .ipynb
    python python/build_notebook.py --execute  # genera y ejecuta todas las celdas con nbclient
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

import nbformat as nbf

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_NB = BASE_DIR.parent / "colab" / "grupo 5 guia 09.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(text)


def code(text: str):
    return nbf.v4.new_code_cell(text)


def _strip_local_imports(source: str, local_modules: tuple[str, ...]) -> str:
    lines = source.splitlines()
    out: list[str] = []
    skip_paren = False
    for line in lines:
        stripped = line.strip()
        if skip_paren:
            if ")" in stripped:
                skip_paren = False
            continue
        if any(
            stripped.startswith(f"from {m} import") or stripped.startswith(f"import {m}")
            for m in local_modules
        ):
            if "(" in stripped and ")" not in stripped:
                skip_paren = True
            continue
        out.append(line)
    return "\n".join(out).strip()


def _slice_between(src: str, start: str | None, end: str | None) -> str:
    i1 = 0 if start is None else src.index(start)
    i2 = len(src) if end is None else src.index(end, i1)
    return src[i1:i2].strip()


def _load_compression_modules() -> dict[str, str]:
    src = (BASE_DIR / "compression.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    # Quitar bloque de imports superiores ya incluidos en setup_code
    src = _slice_between(src, 'MAGIC = b"CMP9"', None)
    return {
        "m1_formato": _slice_between(
            src, 'MAGIC = b"CMP9"', "# ---------------------------------------------------------------------------\n# Entropía, Huffman y Huffman canónico"
        ),
        "m2_entropia": _slice_between(src, "def frequencies(", "def build_huffman_tree("),
        "m3_huffman_funcs": _slice_between(src, "def build_huffman_tree(", "class CanonicalHuffmanCompressor("),
        "m4_huffman_cls": _slice_between(
            src, "class CanonicalHuffmanCompressor(", "# ---------------------------------------------------------------------------\n# RLE binario"
        ),
        "m5_rle": _slice_between(
            src, "class RLECompressor(", "# ---------------------------------------------------------------------------\n# LZ77 con ventana deslizante"
        ),
        "m6_lz77": _slice_between(src, "def _find_longest_match(", "def get_compressor("),
        "m7_factory": _slice_between(src, "def get_compressor(", None),
    }


def _load_resuelto_parts() -> tuple[str, str, str]:
    src = (BASE_DIR / "ejercicios_resueltos.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    src = _slice_between(src, "@dataclass", '\ndef main() -> None:')
    p_r2 = src.index("def canonical_codes_demo(")
    p_r3 = src.index("HEADER = struct.Struct")
    return (
        src[:p_r2].strip(),
        src[p_r2:p_r3].strip(),
        src[p_r3:].strip(),
    )


def _load_case_generator_code() -> str:
    src = (BASE_DIR / "case_generator.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    src = src.split("def materialize_corpus(")[0].strip()
    lines = [line for line in src.splitlines() if "DATASETS_DIR =" not in line]
    return "\n".join(lines).strip()


def _load_test_classes() -> tuple[str, str, str]:
    src = (BASE_DIR / "test_compression.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    src = _strip_local_imports(src, ("cli", "case_generator", "compression"))
    src = src.split("class TestCLI(")[0].strip()

    p1 = src.index("class TestEntropiaYCanonicidad(")
    p2 = src.index("class TestCasosMinimosDeLaGuia(")
    p3 = src.index("class TestIntegridadYFlujosCorruptos(")
    header = src[:p1].strip()
    return (
        header + "\n\n" + src[p1:p2].strip(),
        src[p2:p3].strip(),
        src[p3:].strip(),
    )


def _extract_questions_and_conclusions() -> tuple[str, str]:
    q_raw = (BASE_DIR.parent / "latex" / "secciones" / "05_preguntas_analisis.tex").read_text(encoding="utf-8")
    items = re.findall(r"\\item\s+\\textbf\{([^}]*)\}\s*(.*?)(?=\\item|\\end\{enumerate\})", q_raw, flags=re.S)
    q_lines = ["## 12. Preguntas de análisis (respuestas con evidencia experimental)"]
    for idx, (title, body) in enumerate(items, 1):
        clean = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", body.strip())
        clean = re.sub(r"\\textbf\{([^}]*)\}", r"**\1**", clean)
        clean = re.sub(r"\\emph\{([^}]*)\}", r"*\1*", clean)
        clean = clean.replace(r"\%", "%").replace(r"\,", " ").replace("~", " ")
        clean = clean.replace(r"\text{max\_match}", r"\text{max-match}")
        clean = clean.replace(r"\_", "_")
        clean = re.sub(r"\s+", " ", clean).strip()
        q_lines.append(f"{idx}. **{title}** {clean}")

    c_raw = (BASE_DIR.parent / "latex" / "secciones" / "06_conclusiones.tex").read_text(encoding="utf-8")
    c_body = re.sub(r"(?<!\\)%.*", "", c_raw)
    c_body = re.sub(r"\\section\{[^}]*\}", "", c_body)
    c_body = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", c_body)
    c_body = c_body.replace(r"\_", "_").replace(r"\,", " ").replace(r"\%", "%").strip()
    return "\n".join(q_lines), "## Conclusiones\n\n" + c_body


def build_notebook(execute: bool = False) -> Path:
    mods = _load_compression_modules()
    res1_code, res2_code, res3_code = _load_resuelto_parts()
    case_gen_code = _load_case_generator_code()
    test1_code, test2_code, test3_code = _load_test_classes()
    questions_md, conclusions_md = _extract_questions_and_conclusions()

    setup_code = '''import csv
import hashlib
import heapq
import io
import itertools
import json
import math
import os
import platform
import struct
import sys
import tempfile
import unittest
import zlib
from base64 import b64encode
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from html import escape
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns
from zipfile import ZIP_DEFLATED, ZipFile
from IPython.display import HTML, SVG, display

if sys.version_info < (3, 11):
    raise RuntimeError("Use Python 3.11 o posterior")

DATASETS = {}  # CSV almacenados en memoria; sin archivos auxiliares.
CHARTS = {}    # Gráficos vectoriales SVG generados en memoria.

def show_table(rows, columns=None, limit=30, title=None):
    rows = list(rows)
    if not rows:
        print("Tabla vacía")
        return
    columns = columns or list(rows[0])
    header = "".join(f"<th>{escape(str(k))}</th>" for k in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(row.get(k, '')))}</td>" for k in columns) + "</tr>"
        for row in rows[:limit]
    )
    caption = f"<b>{escape(title)}</b><br>" if title else ""
    display(HTML(
        caption
        + '<div style="overflow-x:auto;max-height:430px;overflow-y:auto">'
        + '<table style="border-collapse:collapse;font-size:12.5px" border="1" cellpadding="5">'
        + f"<thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>"
    ))
    if len(rows) > limit:
        print(f"Se muestran {limit} de {len(rows)} filas.")

def run_tests(*classes):
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in classes)
    buf = io.StringIO()
    outcome = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
    print(buf.getvalue().strip())
    assert outcome.wasSuccessful(), "Fallaron pruebas unitarias"

print(f"Entorno listo: Python {platform.python_version()} ({platform.system()} {platform.machine()}, {os.cpu_count()} núcleos)")'''

    svg_helpers = '''def grouped_bar_svg(filename, title, categories, series, ylabel, log_y=False, note=""):
    """Gráfico SVG de barras agrupadas generado con biblioteca estándar."""
    width, height = 980, 490
    left, right, top, bottom = 85, 775, 55, 405
    colors = ("#1f77b4", "#d62728", "#2ca02c", "#684ca8")
    vals = [y for _, pts in series for y in pts]
    if log_y:
        pos = [v for v in vals if v > 0]
        y_min = math.floor(math.log10(min(pos)))
        y_max = math.ceil(math.log10(max(pos)))
        if y_max == y_min:
            y_max += 1
    else:
        y_min = min(0.0, min(vals))
        y_max = max(0.0, max(vals)) * 1.12
        if y_max == y_min:
            y_max += 1.0

    def yy(v):
        val = math.log10(v) if log_y else v
        return bottom - (bottom - top) * (val - y_min) / (y_max - y_min)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="28" font-size="16" font-family="Arial" font-weight="bold">{escape(title)}</text>',
    ]
    for i in range(6):
        frac = i / 5
        val = y_min + frac * (y_max - y_min)
        disp = 10**val if log_y else val
        py = bottom - frac * (bottom - top)
        parts.append(f'<line x1="{left}" y1="{py:.1f}" x2="{right}" y2="{py:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{left-8}" y="{py+4:.1f}" text-anchor="end" font-size="11" font-family="Arial">{disp:.1f}</text>')

    y_zero = yy(10**y_min if log_y else 0.0)
    parts.append(f'<line x1="{left}" y1="{y_zero:.1f}" x2="{right}" y2="{y_zero:.1f}" stroke="#111" stroke-width="1.2"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#111" stroke-width="1.2"/>')

    n_cat, n_ser = len(categories), len(series)
    slot_w = (right - left) / max(1, n_cat)
    bar_w = (slot_w * 0.72) / max(1, n_ser)
    for ci, cat in enumerate(categories):
        cx = left + (ci + 0.5) * slot_w
        parts.append(f'<text x="{cx:.1f}" y="{bottom+22}" text-anchor="middle" font-size="10.5" font-family="Arial">{escape(cat)}</text>')
        for si, (_, pts) in enumerate(series):
            val = pts[ci]
            bx = cx - (n_ser * bar_w) / 2 + si * bar_w
            if log_y:
                by = yy(max(val, 10**y_min))
                bh = bottom - by
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w-2:.1f}" height="{max(1.0, bh):.1f}" fill="{colors[si % len(colors)]}" opacity="0.88"/>')
            else:
                yv = yy(val)
                top_y, bh = min(yv, y_zero), abs(yv - y_zero)
                parts.append(f'<rect x="{bx:.1f}" y="{top_y:.1f}" width="{bar_w-2:.1f}" height="{max(1.0, bh):.1f}" fill="{colors[si % len(colors)]}" opacity="0.88"/>')

    parts.append(f'<text transform="translate(20 {(top+bottom)/2:.1f}) rotate(-90)" text-anchor="middle" font-size="12" font-family="Arial">{escape(ylabel)}</text>')
    for si, (lbl, _) in enumerate(series):
        ly = 80 + si * 24
        parts.append(f'<rect x="{right+14}" y="{ly-10}" width="14" height="14" fill="{colors[si % len(colors)]}"/>')
        parts.append(f'<text x="{right+34}" y="{ly+1}" font-size="11" font-family="Arial">{escape(lbl)}</text>')
    if note:
        parts.append(f'<text x="{left}" y="{height-12}" font-size="11" font-family="Arial" fill="#374151">{escape(note)}</text>')
    parts.append("</svg>")
    svg = "".join(parts)
    CHARTS[filename] = svg
    display(SVG(data=svg))
    return svg

def stacked_metadata_svg(filename, rows_subset):
    """Gráfico SVG apilado: encabezado+metadatos frente a datos codificados (escala log)."""
    width, height = 980, 460
    left, right, top, bottom = 85, 765, 55, 385
    y_min, y_max = 1.0, 5.2
    def yy(v):
        return bottom - (bottom - top) * (math.log10(max(v, 10.0)) - y_min) / (y_max - y_min)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="28" font-size="16" font-family="Arial" font-weight="bold">Desglose estructural: encabezado+metadatos vs datos codificados (escala log)</text>',
    ]
    for p in range(1, 6):
        py = yy(10**p)
        parts.append(f'<line x1="{left}" y1="{py:.1f}" x2="{right}" y2="{py:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{left-8}" y="{py+4:.1f}" text-anchor="end" font-size="11" font-family="Arial">10^{p}</text>')
    parts.append(f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="#111" stroke-width="1.2"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#111" stroke-width="1.2"/>')

    slot_w = (right - left) / len(rows_subset)
    bw = slot_w * 0.62
    for idx, (lbl, meta_b, data_b) in enumerate(rows_subset):
        cx = left + (idx + 0.5) * slot_w
        bx = cx - bw / 2
        y_meta = yy(meta_b)
        y_tot = yy(meta_b + data_b)
        parts.append(f'<rect x="{bx:.1f}" y="{y_meta:.1f}" width="{bw:.1f}" height="{max(2.0, bottom - y_meta):.1f}" fill="#f59e0b" stroke="#222"/>')
        if data_b > 0:
            parts.append(f'<rect x="{bx:.1f}" y="{y_tot:.1f}" width="{bw:.1f}" height="{max(1.0, y_meta - y_tot):.1f}" fill="#2563eb" opacity="0.88" stroke="#222"/>')
        l1, l2 = lbl.split("\\n")
        parts.append(f'<text x="{cx:.1f}" y="{bottom+18}" text-anchor="middle" font-size="9.5" font-family="Arial">{escape(l1)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{bottom+31}" text-anchor="middle" font-size="9.5" font-family="Arial" font-weight="bold">{escape(l2)}</text>')

    parts.append(f'<rect x="{right+14}" y="75" width="14" height="14" fill="#f59e0b"/><text x="{right+34}" y="86" font-size="11" font-family="Arial">Encabezado + Metadatos</text>')
    parts.append(f'<rect x="{right+14}" y="100" width="14" height="14" fill="#2563eb"/><text x="{right+34}" y="111" font-size="11" font-family="Arial">Datos codificados</text>')
    parts.append("</svg>")
    svg = "".join(parts)
    CHARTS[filename] = svg
    display(SVG(data=svg))
    return svg

print("Utilidades SVG listas.")'''

    didactic_huff_code = '''def render_didactic_huffman_svg(sample=b"ABRACADABRA"):
    """Traza didáctica de Huffman: combinaciones en cola, árbol binario y tabla canónica."""
    freq = frequencies(sample)
    trace = []
    tree = build_huffman_tree(freq, trace=trace)
    lengths = build_code_lengths(tree)
    canon = canonical_codes(lengths)
    h_val, l_val = entropy(freq), average_code_length(freq, lengths)

    coords, leaf_x = {}, [0]
    def place(node, depth):
        if node.symbol is not None:
            x = leaf_x[0]
            leaf_x[0] += 1
            coords[id(node)] = (x, depth)
            return x
        xs = []
        if node.left is not None:
            xs.append(place(node.left, depth + 1))
        if node.right is not None:
            xs.append(place(node.right, depth + 1))
        x = sum(xs) / len(xs)
        coords[id(node)] = (x, depth)
        return x
    place(tree, 0)
    max_x = max(x for x, _ in coords.values()) or 1
    max_d = max(d for _, d in coords.values()) or 1
    def tx(x): return 405 + (x / max_x) * 245
    def ty(d): return 100 + (d / max_d) * 245

    w, h = 1060, 420
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="16" y="25" font-size="15" font-family="Arial" font-weight="bold">Visualización didáctica Huffman canónico: {escape(repr(sample))} (H={h_val:.4f}, L={l_val:.4f})</text>',
        '<text x="16" y="52" font-size="12.5" font-family="Arial" font-weight="bold">1. Combinaciones sucesivas</text>',
    ]
    for i, item in enumerate(trace):
        y = 68 + i * 78
        q_txt = ", ".join(lbl if lbl.startswith("[") else f"{lbl}({f})" for f, lbl in item["cola_restante"])
        parts.append(f'<rect x="16" y="{y}" width="350" height="66" rx="5" fill="#f8fafc" stroke="#94a3b8"/>')
        parts.append(f'<text x="24" y="{y+20}" font-size="11" font-family="Arial" font-weight="bold">Paso {item["paso"]}: {escape(item["decision"])}</text>')
        parts.append(f'<text x="24" y="{y+44}" font-size="10.5" font-family="Arial" fill="#334155">Cola: [{escape(q_txt)}]</text>')

    parts.append('<text x="390" y="52" font-size="12.5" font-family="Arial" font-weight="bold">2. Árbol binario final</text>')
    def draw_edges(node):
        x0, d0 = coords[id(node)]
        for child, bit, dx in ((node.left, "0", -11), (node.right, "1", 11)):
            if child is not None:
                x1, d1 = coords[id(child)]
                parts.append(f'<line x1="{tx(x0):.1f}" y1="{ty(d0):.1f}" x2="{tx(x1):.1f}" y2="{ty(d1):.1f}" stroke="#475569" stroke-width="2"/>')
                parts.append(f'<text x="{(tx(x0)+tx(x1))/2 + dx:.1f}" y="{(ty(d0)+ty(d1))/2:.1f}" font-size="11.5" font-family="Arial" font-weight="bold" fill="{"#0b5394" if bit=="0" else "#b45309"}">{bit}</text>')
                draw_edges(child)
    def draw_nodes(node):
        x, d = coords[id(node)]
        cx, cy = tx(x), ty(d)
        leaf = node.symbol is not None
        fc, ec = ("#d1e7dd", "#146c43") if leaf else ("#cfe2ff", "#084298")
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{"21" if leaf else "17"}" fill="{fc}" stroke="{ec}" stroke-width="2"/>')
        lbl = f"{chr(node.symbol)}({node.freq})" if leaf else str(node.freq)
        parts.append(f'<text x="{cx:.1f}" y="{cy+4:.1f}" text-anchor="middle" font-size="11" font-family="Arial" font-weight="bold">{escape(lbl)}</text>')
        if node.left is not None:
            draw_nodes(node.left)
        if node.right is not None:
            draw_nodes(node.right)
    draw_edges(tree)
    draw_nodes(tree)

    parts.append('<text x="695" y="52" font-size="12.5" font-family="Arial" font-weight="bold">3. Tabla canónica ordenada</text>')
    for ci, hd in enumerate(("Símbolo", "Freq", "l_i", "Canónico")):
        parts.append(f'<rect x="{695+ci*86}" y="68" width="84" height="28" fill="#1f4e78"/>')
        parts.append(f'<text x="{737+ci*86}" y="86" text-anchor="middle" font-size="11" font-family="Arial" font-weight="bold" fill="white">{hd}</text>')
    for ri, (sym, ln) in enumerate(sorted(lengths.items(), key=lambda x: (x[1], x[0]))):
        ry = 98 + ri * 30
        bg = "#f8fafc" if ri % 2 == 0 else "#ffffff"
        for ci, rv in enumerate((f"{chr(sym)} (0x{sym:02X})", str(freq[sym]), str(ln), canon[sym])):
            parts.append(f'<rect x="{695+ci*86}" y="{ry}" width="84" height="28" fill="{bg}" stroke="#cbd5e1"/>')
            parts.append(f'<text x="{737+ci*86}" y="{ry+18}" text-anchor="middle" font-size="11" font-family="monospace">{escape(rv)}</text>')
    parts.append("</svg>")
    svg = "".join(parts)
    CHARTS["fig_didactica_huffman.svg"] = svg
    display(SVG(data=svg))

render_didactic_huffman_svg()'''

    didactic_lz77_code = '''def render_didactic_lz77_svg(sample=b"ABABABCABABA"):
    """Traza didáctica de LZ77: ventana y prelectura antes y después de cada token."""
    tokens, steps = lz77_tokenize(sample, window_size=12, min_match=3, max_match=18, trace=True)
    text_s = sample.decode("ascii")
    w, h = 1040, 82 + len(steps) * 90
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="16" y="26" font-size="15" font-family="Arial" font-weight="bold">Visualización didáctica LZ77: {escape(repr(text_s))} (ventana=12, min_match=3, tokens={len(tokens)})</text>',
    ]
    def draw_strip(x0, y0, cursor, highlight_end=None):
        box_w = 27
        for idx, ch in enumerate(text_s):
            if idx < max(0, cursor - 12):
                fc, ec = "#f1f5f9", "#cbd5e1"
            elif idx < cursor:
                fc, ec = "#dbeafe", "#2563eb"
            elif highlight_end is not None and cursor <= idx < highlight_end:
                fc, ec = "#fde68a", "#d97706"
            else:
                fc, ec = "#dcfce7", "#16a34a"
            parts.append(f'<rect x="{x0+idx*box_w}" y="{y0}" width="{box_w-2}" height="22" rx="3" fill="{fc}" stroke="{ec}"/>')
            parts.append(f'<text x="{x0+idx*box_w+12.5}" y="{y0+15}" text-anchor="middle" font-size="11" font-family="monospace" font-weight="bold">{escape(ch)}</text>')
        cx = x0 + cursor * box_w - 1
        parts.append(f'<line x1="{cx}" y1="{y0-3}" x2="{cx}" y2="{y0+25}" stroke="#dc2626" stroke-width="2.2"/>')

    for i, st in enumerate(steps):
        y = 50 + i * 88
        bg = "#fffbeb" if st["token"][0] == "M" else "#f8fafc"
        bd = "#d97706" if st["token"][0] == "M" else "#94a3b8"
        parts.append(f'<rect x="16" y="{y}" width="1008" height="78" rx="5" fill="{bg}" stroke="{bd}"/>')
        parts.append(f'<text x="26" y="{y+19}" font-size="11.5" font-family="Arial" font-weight="bold">Paso {st["paso"]} | {escape(st["decision"])}</text>')
        parts.append(f'<text x="26" y="{y+36}" font-size="10.5" font-family="Arial" fill="#334155">Antes (pos={st["pos_antes"]}): ventana={escape(repr(st["ventana_antes"].decode()))}</text>')
        draw_strip(26, y + 43, st["pos_antes"], st["pos_despues"])
        parts.append(f'<text x="530" y="{y+36}" font-size="10.5" font-family="Arial" fill="#334155">Después (pos={st["pos_despues"]}): ventana={escape(repr(st["ventana_despues"].decode()))}</text>')
        draw_strip(530, y + 43, st["pos_despues"], None)
    parts.append("</svg>")
    svg = "".join(parts)
    CHARTS["fig_didactica_lz77.svg"] = svg
    display(SVG(data=svg))

render_didactic_lz77_svg()'''

    exp_sizes_code = '''def medir_roundtrip(compressor, data, repeticiones=10):
    _w = compressor.compress(data)
    assert compressor.decompress(_w) == data
    tiempos_c, tiempos_d, payload = [], [], None
    for _ in range(repeticiones):
        t0 = perf_counter_ns()
        cur = compressor.compress(data)
        tiempos_c.append(perf_counter_ns() - t0)
        t0 = perf_counter_ns()
        restored = compressor.decompress(cur)
        tiempos_d.append(perf_counter_ns() - t0)
        assert restored == data
        if payload is None:
            payload = cur
        else:
            assert cur == payload
    return {
        "original_bytes": len(data), "compressed_bytes": len(payload),
        "compression_min_ns": min(tiempos_c), "compression_median_ns": int(median(tiempos_c)), "compression_max_ns": max(tiempos_c),
        "decompression_min_ns": min(tiempos_d), "decompression_median_ns": int(median(tiempos_d)), "decompression_max_ns": max(tiempos_d),
    }

DATASETS["entorno_ejecucion.csv"] = [
    {"parametro": "python_version", "valor": platform.python_version()},
    {"parametro": "os", "valor": f"{platform.system()} {platform.release()} ({platform.machine()})"},
    {"parametro": "repeticiones", "valor": 10},
    {"parametro": "lz77_parametros", "valor": "window=4096, min_match=3, max_match=18"},
]
show_table(DATASETS["entorno_ejecucion.csv"], title="Entorno de ejecución y parámetros")

comp_rows, huff_rows, expansion_rows, verif_rows = [], [], [], []
factories = (("huffman_canonico", CanonicalHuffmanCompressor), ("rle", RLECompressor), ("lz77", LZ77Compressor))

for item in corpus:
    data = item["data"]
    h_orig = hashlib.sha256(data).hexdigest()
    freq = frequencies(data)
    h_val = entropy(freq)
    lengths = build_code_lengths(build_huffman_tree(freq))
    l_val = average_code_length(freq, lengths)
    eta = (h_val / l_val) if l_val > 0 else (1.0 if not data else 0.0)
    theo_bytes = math.ceil((len(data) * l_val) / 8.0) if data else 0

    for alg_name, factory in factories:
        comp = factory()
        timing = medir_roundtrip(comp, data, 10)
        payload = comp.compress(data)
        st = comp.stats()
        restored = comp.decompress(payload)
        h_rest = hashlib.sha256(restored).hexdigest()
        exact = (restored == data) and (h_orig == h_rest)
        assert exact

        if alg_name == "huffman_canonico":
            huff_rows.append({
                "archivo": item["archivo"], "original_bytes": len(data),
                "simbolos_distintos": st.get("simbolos_distintos", 0),
                "entropy_H": round(h_val, 6), "avg_length_L": round(l_val, 6),
                "efficiency_eta": round(eta, 6), "theoretical_payload_bytes": theo_bytes,
                "actual_data_bytes": st["data_bytes"],
                "header_plus_metadata_bytes": st["header_bytes"] + st["metadata_bytes"],
                "total_bytes": st["total_bytes"],
            })

        comp_rows.append({
            "archivo": item["archivo"], "categoria": item["categoria"], "algoritmo": alg_name,
            "original_bytes": st["original_bytes"], "header_bytes": st["header_bytes"],
            "metadata_bytes": st["metadata_bytes"], "data_bytes": st["data_bytes"],
            "padding_bits": st["padding_bits"], "total_bytes": st["total_bytes"],
            "compression_ratio": round(st["compression_ratio"], 4),
            "savings_pct": round(st["savings_pct"], 2),
            "comp_min_ms": round(timing["compression_min_ns"] / 1e6, 3),
            "comp_med_ms": round(timing["compression_median_ns"] / 1e6, 3),
            "comp_max_ms": round(timing["compression_max_ns"] / 1e6, 3),
            "decomp_min_ms": round(timing["decompression_min_ns"] / 1e6, 3),
            "decomp_med_ms": round(timing["decompression_median_ns"] / 1e6, 3),
            "decomp_max_ms": round(timing["decompression_max_ns"] / 1e6, 3),
            "sha256_original": h_orig[:16], "exact_match": exact,
        })
        verif_rows.append({
            "archivo": item["archivo"], "algoritmo": alg_name,
            "sha256_original": h_orig[:16], "sha256_restored": h_rest[:16], "exact_match": exact,
        })
        if st["total_bytes"] > len(data):
            expansion_rows.append({
                "archivo": item["archivo"], "algoritmo": alg_name,
                "original_bytes": len(data),
                "encabezado_y_metadatos": st["header_bytes"] + st["metadata_bytes"],
                "datos_codificados": st["data_bytes"],
                "total_bytes": st["total_bytes"], "incremento_bytes": st["total_bytes"] - len(data),
            })

DATASETS["comparacion_algoritmos.csv"] = comp_rows
DATASETS["huffman_entropia.csv"] = huff_rows
DATASETS["casos_expansion.csv"] = expansion_rows
DATASETS["resumen_verificacion.csv"] = verif_rows

show_table(comp_rows, columns=["archivo", "algoritmo", "original_bytes", "header_bytes", "metadata_bytes", "data_bytes", "total_bytes", "compression_ratio", "savings_pct", "exact_match"], title="Comparación integral de tamaños y verificación SHA-256 (27 casos)")'''

    chart_ahorro_code = '''lookup = {(r["archivo"], r["algoritmo"]): r for r in DATASETS["comparacion_algoritmos.csv"]}
cats_ahorro = ["03_pocos_bytes.bin", "04_unico_simbolo.bin", "05_texto_espanol.txt", "06_patrones_repetitivos.bin", "07_uniforme_256.bin", "08_aleatorio.bin", "09_imagen_comprimida.png"]
short_ahorro = ["Pocos B", "Único símb.", "Texto esp.", "Patrones", "Uniforme", "Aleatorio", "PNG compr."]
grouped_bar_svg(
    "fig1_ahorro_por_archivo.svg",
    "Porcentaje de ahorro real por archivo y algoritmo (incluye encabezado y metadatos)",
    short_ahorro,
    [
        ("Huffman canónico", [lookup[(f, "huffman_canonico")]["savings_pct"] for f in cats_ahorro]),
        ("RLE binario", [lookup[(f, "rle")]["savings_pct"] for f in cats_ahorro]),
        ("LZ77 (4 KiB)", [lookup[(f, "lz77")]["savings_pct"] for f in cats_ahorro]),
    ],
    "Ahorro (%)",
    log_y=False,
    note="Valores negativos indican expansión por metadatos o baja redundancia.",
)'''

    tiempos_e2e_code = '''selected_e2e = ("04_unico_simbolo.bin", "05_texto_espanol.txt", "06_patrones_repetitivos.bin", "08_aleatorio.bin", "09_imagen_comprimida.png")
short_t = ["Único símb.", "Texto esp.", "Patrones", "Aleatorio", "PNG compr."]
e2e_rows = []
with tempfile.TemporaryDirectory() as tmp:
    tmp_dir = Path(tmp)
    for item in corpus:
        if item["archivo"] not in selected_e2e:
            continue
        src_p = tmp_dir / item["archivo"]
        src_p.write_bytes(item["data"])
        for alg_name, factory in factories:
            cmp_p, out_p = tmp_dir / f"{item['id']}.{alg_name}.cmp9", tmp_dir / f"{item['id']}.{alg_name}.out"
            _wc = factory()
            cmp_p.write_bytes(_wc.compress(src_p.read_bytes()))
            out_p.write_bytes(_wc.decompress(cmp_p.read_bytes()))
            tc, td = [], []
            for _ in range(10):
                c = factory()
                t0 = perf_counter_ns()
                cmp_p.write_bytes(c.compress(src_p.read_bytes()))
                tc.append(perf_counter_ns() - t0)
                t0 = perf_counter_ns()
                out_p.write_bytes(c.decompress(cmp_p.read_bytes()))
                td.append(perf_counter_ns() - t0)
            core = lookup[(item["archivo"], alg_name)]
            e2e_rows.append({
                "archivo": item["archivo"], "algoritmo": alg_name,
                "comp_min_ms": core["comp_min_ms"], "comp_med_ms": core["comp_med_ms"], "comp_max_ms": core["comp_max_ms"],
                "e2e_comp_ms": round(median(tc) / 1e6, 3),
                "decomp_min_ms": core["decomp_min_ms"], "decomp_med_ms": core["decomp_med_ms"], "decomp_max_ms": core["decomp_max_ms"],
                "e2e_decomp_ms": round(median(td) / 1e6, 3),
            })
DATASETS["comparacion_e2e_disco.csv"] = e2e_rows
show_table(e2e_rows, title="Tiempos en núcleo (mín./med./máx.) y medición E2E con disco (ms)")

grouped_bar_svg(
    "fig2a_tiempo_compresion.svg",
    "Tiempo mediano de compresión en núcleo (ms, escala logarítmica)",
    short_t,
    [
        ("Huffman canónico", [lookup[(f, "huffman_canonico")]["comp_med_ms"] for f in selected_e2e]),
        ("RLE binario", [lookup[(f, "rle")]["comp_med_ms"] for f in selected_e2e]),
        ("LZ77 (4 KiB)", [lookup[(f, "lz77")]["comp_med_ms"] for f in selected_e2e]),
    ],
    "Compresión (ms)",
    log_y=True,
)
grouped_bar_svg(
    "fig2b_tiempo_descompresion.svg",
    "Tiempo mediano de descompresión en núcleo (ms, escala logarítmica)",
    short_t,
    [
        ("Huffman canónico", [lookup[(f, "huffman_canonico")]["decomp_med_ms"] for f in selected_e2e]),
        ("RLE binario", [lookup[(f, "rle")]["decomp_med_ms"] for f in selected_e2e]),
        ("LZ77 (4 KiB)", [lookup[(f, "lz77")]["decomp_med_ms"] for f in selected_e2e]),
    ],
    "Descompresión (ms)",
    log_y=True,
)'''

    meta_expansion_code = '''show_table(DATASETS["casos_expansion.csv"], title="Casos donde los metadatos o baja redundancia expanden el tamaño (Sc > So)")
subset_meta = []
for fname, short in (("03_pocos_bytes.bin", "Pocos B"), ("05_texto_espanol.txt", "Texto esp."), ("08_aleatorio.bin", "Aleatorio")):
    for alg_k, alg_s in (("huffman_canonico", "Huff"), ("rle", "RLE"), ("lz77", "LZ77")):
        r = lookup[(fname, alg_k)]
        subset_meta.append((f"{short}\\n{alg_s}", r["header_bytes"] + r["metadata_bytes"], r["data_bytes"]))
stacked_metadata_svg("fig3_desglose_metadatos_datos.svg", subset_meta)'''

    entropia_chart_code = '''show_table(DATASETS["huffman_entropia.csv"], title="Entropía H(X), longitud promedio L y eficiencia en Huffman canónico")
h_rows = [r for r in DATASETS["huffman_entropia.csv"] if r["original_bytes"] > 0]
grouped_bar_svg(
    "fig4_entropia_vs_longitud.svg",
    "Cota de Shannon H(X) <= L < H(X)+1 frente a costo real total (bits/byte)",
    [r["archivo"][:10] for r in h_rows],
    [
        ("H(X)", [r["entropy_H"] for r in h_rows]),
        ("L Huffman", [r["avg_length_L"] for r in h_rows]),
        ("Costo real (acotado 16)", [min(r["total_bytes"] * 8.0 / r["original_bytes"], 16.0) for r in h_rows]),
    ],
    "Bits / byte",
    log_y=False,
)'''

    sens_code = '''sens_rows = []
for item in corpus:
    if item["id"] in ("05_texto_espanol", "06_patrones_repetitivos"):
        for win, min_m, max_m in ((64, 3, 18), (512, 3, 18), (4096, 3, 6), (4096, 3, 18)):
            c = LZ77Compressor(window_size=win, min_match=min_m, max_match=max_m)
            t = medir_roundtrip(c, item["data"], 5)
            _ = c.compress(item["data"])
            st = c.stats()
            sens_rows.append({
                "archivo": item["archivo"], "window_size": win, "max_match": max_m,
                "total_bytes": st["total_bytes"], "savings_pct": round(st["savings_pct"], 2),
                "literales": st["literales"], "coincidencias": st["coincidencias"],
                "comp_ms": round(t["compression_median_ns"] / 1e6, 2),
            })
DATASETS["lz77_parametros.csv"] = sens_rows
show_table(sens_rows, title="Sensibilidad de LZ77 a tamaño de ventana y coincidencia máxima")'''

    audit_code = '''assert len(DATASETS) == 7 and len(CHARTS) == 7
assert len(DATASETS["comparacion_algoritmos.csv"]) == 27
assert len(DATASETS["comparacion_e2e_disco.csv"]) == 15
assert all(r["exact_match"] for r in DATASETS["comparacion_algoritmos.csv"])
assert all(r["entropy_H"] <= r["avg_length_L"] + 1e-6 for r in DATASETS["huffman_entropia.csv"] if r["original_bytes"] > 0)
assert any(r["algoritmo"] == "rle" for r in DATASETS["casos_expansion.csv"])
print("Auditoría aprobada: 7 CSV en memoria, 7 gráficos SVG visibles y 27/27 reconstrucciones SHA-256 exactas.")'''

    zip_code = '''buffer = io.BytesIO()
with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
    for name, rows in DATASETS.items():
        if rows:
            txt = io.StringIO(newline="")
            writer = csv.DictWriter(txt, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
            archive.writestr(f"results/{name}", txt.getvalue().encode("utf-8"))
    for name, svg in CHARTS.items():
        archive.writestr(f"figures/{name}", svg.encode("utf-8"))

payload = b64encode(buffer.getvalue()).decode("ascii")
display(HTML(
    f'<p><b>Evidencias completas en memoria ({len(DATASETS)} CSV, {len(CHARTS)} gráficos SVG):</b></p>'
    f'<a download="evidencias_guia09.zip" href="data:application/zip;base64,{payload}" '
    f'style="background-color:#1a73e8;color:white;padding:8px 14px;border-radius:4px;'
    f'text-decoration:none;font-weight:bold;display:inline-block">Descargar ZIP de evidencias</a>'
))
print("Sesión autónoma Guía 09 finalizada.")'''

    cells = [
        md(
            "# Guía de laboratorio 09 — Algoritmos de compresión sin pérdida\n"
            "**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**\n\n"
            "**Integrantes:** Choquenaira Quispe, Noe Franklin (133962); Porroa Sivana, Yeni Ruth (120893); "
            "Quispe Rimachi, Romario (164257); Yaranga Achahui, Aldo (103179).\n\n"
            "Cuaderno modular y autónomo: cada ejercicio y cada módulo tiene su título explicativo encima "
            "y su resultado o gráfico inmediatamente debajo, sin `%%writefile` ni archivos externos."
        ),
        md("## 1. Preparación del entorno y funciones auxiliares"),
        code(setup_code),
        md("## 8. Ejercicios resueltos (código exacto y resultado debajo de cada ejercicio)"),
        md("### 8.1 Ejercicio resuelto 1: Huffman completo sobre bytes (`b\"AAAABBCD\"`)"),
        code(res1_code + "\n\nr1 = resuelto_1()\nshow_table([r1], title='Resuelto 1: códigos, bits totales, H(X) y L sobre b\"AAAABBCD\"')"),
        md("### 8.2 Ejercicio resuelto 2: reconstrucción Huffman canónica desde longitudes"),
        code(res2_code + "\n\nr2 = resuelto_2()\nshow_table([r2], title='Resuelto 2: códigos canónicos y flujo codificado')"),
        md("### 8.3 Ejercicio resuelto 3: RLE binario y tamaño total ($S_c = 8 + 3r$)"),
        code(res3_code + "\n\nr3 = resuelto_3()\nshow_table([r3], title='Resuelto 3: compresión RLE sobre b\"AAAAAABBBBCCCCCCCCCC\"')"),
        md("## 9.1 Ejercicio propuesto 1: biblioteca integrada `CMP9` por módulos"),
        md("### Módulo 1: Interfaz común `Compressor`, `CompressionStats` y encabezado binario `CMP9`"),
        code(mods["m1_formato"] + "\n\nhdr = _pack_header(ALG_HUFFMAN)\nprint('Encabezado CMP9 (6 B):', hdr, '| versión:', FORMAT_VERSION, '| algoritmos:', ALG_NAMES)"),
        md("### Módulo 2: Frecuencias, entropía de Shannon $H(X)$ y longitud promedio $L$"),
        code(mods["m2_entropia"] + "\n\nf_demo = frequencies(b'UNSAAC_CUSCO_2026')\nprint('Símbolos distintos:', len(f_demo), '| H(X):', round(entropy(f_demo), 4), 'bits/símbolo')"),
        md("### Módulo 3: Árbol de Huffman, longitudes, códigos canónicos y empaquetado de bits"),
        code(mods["m3_huffman_funcs"] + "\n\n_t = build_huffman_tree(frequencies(b'AAAB'))\n_l = build_code_lengths(_t)\n_c = canonical_codes(_l)\n_packed, _pad = _pack_canonical_bitstream(b'AAAB', _c)\nprint('Códigos:', _c, '| bytes empaquetados:', _packed.hex(), '| padding_bits:', _pad)"),
        md("### Módulo 4: Compresor `CanonicalHuffmanCompressor` (metadatos + flujo empaquetado)"),
        code(mods["m4_huffman_cls"] + "\n\n_hc = CanonicalHuffmanCompressor()\n_hp = _hc.compress('Compresión UNSAAC ñ áéíóú'.encode('utf-8'))\nassert _hc.decompress(_hp) == 'Compresión UNSAAC ñ áéíóú'.encode('utf-8')\nshow_table([_hc.stats()], title='Prueba de CanonicalHuffmanCompressor con texto UTF-8')"),
        md("### Módulo 5: Compresor `RLECompressor` y funciones `rle_encode` / `rle_decode`"),
        code(mods["m5_rle"] + "\n\n_rc = RLECompressor()\n_rp = rle_encode(b'Z' * 70000)\nassert rle_decode(_rp) == b'Z' * 70000\n_rc.decompress(_rp)\nshow_table([_rc.stats()], title='Prueba de RLECompressor con corrida de 70 000 bytes (> 65 535)')"),
        md("### Módulo 6: Ventana deslizante `lz77_tokenize` y compresor `LZ77Compressor`"),
        code(mods["m6_lz77"] + "\n\n_lc = LZ77Compressor()\n_lp = lz77_encode(b'ABABABCABABA' * 3)\nassert lz77_decode(_lp) == b'ABABABCABABA' * 3\n_lc.decompress(_lp)\nshow_table([_lc.stats()], title='Prueba de LZ77Compressor con coincidencias y solapamiento')"),
        md("### Módulo 7: Fábrica `get_compressor` y verificación integral `roundtrip` + `inspect`"),
        code(mods["m7_factory"] + "\n\n_muestra = b'ALGORITMOS_UNSAAC_' * 4\n_res_cli = []\nfor _alg in ('huffman', 'rle', 'lz77'):\n    _c = get_compressor(_alg)\n    _p = _c.compress(_muestra)\n    _dec = _c.decompress(_p)\n    assert _dec == _muestra and hashlib.sha256(_dec).hexdigest() == hashlib.sha256(_muestra).hexdigest()\n    _info = inspect_payload(_p)\n    _info['sha256_ok'] = True\n    _res_cli.append(_info)\nshow_table(_res_cli, title='Inspección de encabezados CMP9 y verificación SHA-256 por algoritmo')"),
        md("### Visualización obligatoria 1: Huffman canónico paso a paso (cola, árbol binario y tabla canónica)"),
        code(didactic_huff_code),
        md("### Visualización obligatoria 2: LZ77 paso a paso (ventana y prelectura antes/después de cada token)"),
        code(didactic_lz77_code),
        md("### Corpus determinista (9 archivos CC0, incluido PNG generado con `zlib`)"),
        code(case_gen_code + "\n\ncorpus = build_benchmark_corpus()\nshow_table([{'archivo': x['archivo'], 'categoria': x['categoria'], 'bytes': len(x['data']), 'procedencia': x['procedencia']} for x in corpus], title='Conjunto mínimo de datos (9 archivos CC0)')"),
        md("### Pruebas unitarias A: entropía, propiedad prefijo y canonicidad (`TestEntropiaYCanonicidad`)"),
        code(test1_code + "\n\nrun_tests(TestEntropiaYCanonicidad)"),
        md("### Pruebas unitarias B: los 14 casos mínimos de la guía (`TestCasosMinimosDeLaGuia`)"),
        code(test2_code + "\n\nrun_tests(TestCasosMinimosDeLaGuia)"),
        md("### Pruebas unitarias C: truncamiento byte a byte y flujos corruptos (`TestIntegridadYFlujosCorruptos`)"),
        code(test3_code + "\n\nrun_tests(TestIntegridadYFlujosCorruptos)"),
        md("## 9.2 Ejercicio propuesto 2: pruebas diferenciales y análisis experimental"),
        md("### Utilidades de gráficos vectoriales SVG en memoria"),
        code(svg_helpers),
        md("### Experimento 1: entorno, mediciones en núcleo (10 repeticiones) y tabla de tamaños + SHA-256"),
        code(exp_sizes_code),
        md("### Gráfico 1: porcentaje de ahorro real por tipo de archivo y algoritmo"),
        code(chart_ahorro_code),
        md("### Experimento 2: tiempos en núcleo (`mín / med / máx`) vs disco (E2E) y gráficos compresión/descompresión"),
        code(tiempos_e2e_code),
        md("### Experimento 3: casos de expansión ($S_c > S_o$) y desglose metadatos frente a datos codificados"),
        code(meta_expansion_code),
        md("### Experimento 4: entropía $H(X)$, longitud promedio $L$, eficiencia $\\eta$ y cota de Shannon"),
        code(entropia_chart_code),
        md("### Experimento 5: sensibilidad de LZ77 a tamaño de ventana y coincidencia máxima"),
        code(sens_code),
        md("### Auditoría final en memoria (7 CSV, 7 SVG y 27/27 hashes SHA-256)"),
        code(audit_code),
        md(questions_md),
        md(conclusions_md),
        md("## Descarga opcional de evidencias (CSV + SVG)"),
        code(zip_code),
    ]

    nb = nbf.v4.new_notebook(cells=cells)
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb["metadata"]["language_info"] = {"name": "python", "version": "3.12"}

    if execute:
        from nbclient import NotebookClient
        NotebookClient(nb, timeout=240, kernel_name="python3").execute()

    OUTPUT_NB.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_NB.write_text(nbf.writes(nb), encoding="utf-8")
    print(f"Cuaderno generado en {OUTPUT_NB} (celdas={len(nb.cells)}, ejecutado={execute})")
    return OUTPUT_NB


def main() -> None:
    parser = argparse.ArgumentParser(description="Construye el cuaderno autónomo Guía 09")
    parser.add_argument("--execute", action="store_true", help="Ejecuta el cuaderno con nbclient")
    args = parser.parse_args()
    build_notebook(execute=args.execute)


if __name__ == "__main__":
    main()
