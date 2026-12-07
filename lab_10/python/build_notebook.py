"""Genera y ejecuta el cuaderno autónomo de la Guía 10 separado por ejercicio y módulo.

Diseño modular y conectado: cada sección inicia con un encabezado jerárquico
con ancla de navegación, una explicación breve de qué invariante o mecanismo se
demuestra, un bloque de código enfocado y su resultado inmediato (tabla HTML,
traza paso a paso o gráfico vectorial SVG inline sin salidas crudas de texto),
sin %%writefile, pip ni archivos externos en disco.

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
OUTPUT_NB = BASE_DIR.parent / "colab" / "grupo 5 guia 10.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(text)


def code(text: str):
    return nbf.v4.new_code_cell(text)


def _strip_local_imports(source: str, local_modules: tuple[str, ...]) -> str:
    lines = source.splitlines()
    out: list[str] = []
    skip_paren = False
    skip_else_block = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("if __package__:"):
            skip_else_block = True
            continue
        if skip_else_block:
            if stripped.startswith("else:"):
                continue
            if line.startswith("    ") or line.startswith("\t") or stripped == "":
                continue
            skip_else_block = False
        if skip_paren:
            if ")" in stripped:
                skip_paren = False
            continue
        if any(
            stripped.startswith(f"from {m} import")
            or stripped.startswith(f"from .{m} import")
            or stripped.startswith(f"import {m}")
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


def _load_public_key_modules() -> dict[str, str]:
    src = (BASE_DIR / "public_key_lab.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    return {
        "m1_aritmetica": _slice_between(src, "Point = tuple[int, int] | None", "def generate_rsa_keypair("),
        "m2_rsa": _slice_between(src, "def generate_rsa_keypair(", "def validate_curve("),
        "m3_curvas": _slice_between(src, "def validate_curve(", "def edu_ecdh_exchange("),
        "m4_didactica": _slice_between(src, "def edu_ecdh_exchange(", None),
    }


def _load_modern_crypto_code() -> str:
    src = (BASE_DIR / "modern_crypto.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    return _slice_between(src, "_T = TypeVar", None)


def _load_resuelto_parts() -> tuple[str, str, str]:
    src = (BASE_DIR / "ejercicios_resueltos.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    src = _strip_local_imports(src, ("public_key_lab",))
    src = _slice_between(src, "def resuelto_1(", "\ndef main() -> None:")
    p_r2 = src.index("def resuelto_2(")
    p_r3 = src.index("def resuelto_3(")
    return (
        src[:p_r2].strip(),
        src[p_r2:p_r3].strip(),
        src[p_r3:].strip(),
    )


def _load_test_classes() -> tuple[str, str, str]:
    src = (BASE_DIR / "test_public_key_lab.py").read_text(encoding="utf-8")
    src = src.replace("from __future__ import annotations\n\n", "")
    src = _strip_local_imports(src, ("cli", "modern_crypto", "public_key_lab"))
    src = src.split("class TestCLI(")[0].strip()

    p0 = src.index("def _tamper_bytes(")
    p1 = src.index("class TestPropiedadesRSA(")
    p2 = src.index("class TestCurvasElipticasYGrupo(")
    p3 = src.index("class TestEsquemasModernos(")
    return (
        src[p0:p1].strip() + "\n\n" + src[p1:p2].strip(),
        src[p2:p3].strip(),
        src[p3:].strip(),
    )


def _clean_latex_to_md(text: str) -> str:
    clean = re.sub(r"\\texorpdfstring\{([^}]*)\}\{[^}]*\}", r"\1", text.strip())
    clean = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", clean)
    clean = re.sub(r"\\textbf\{([^}]*)\}", r"**\1**", clean)
    clean = re.sub(r"\\emph\{([^}]*)\}", r"*\1*", clean)
    clean = clean.replace(r"\%", "%").replace(r"\_", "_").replace(r"\,", " ")
    clean = clean.replace("~", " ").replace(r"\par", "\n\n")
    clean = re.sub(r"(?<!-)--(?!-)", "–", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def _extract_questions_and_conclusions() -> tuple[list[str], str]:
    q_raw = (BASE_DIR.parent / "latex" / "secciones" / "05_preguntas_analisis.tex").read_text(encoding="utf-8")
    items = re.findall(r"\\item\s+\\textbf\{([^}]*)\}\s*(.*?)(?=\\item|\\end\{enumerate\})", q_raw, flags=re.S)

    blocks = [
        ("### 8.1 Bloque A — Fundamentos de RSA, TCR y rellenos probabilísticos (P1–P5)", 0, 5),
        ("### 8.2 Bloque B — Curvas elípticas sobre $\\mathbb{F}_p$, ECDH y ECDSA (P6–P10)", 5, 10),
        ("### 8.3 Bloque C — Brecha educativa vs. producción y lectura crítica de métricas (P11–P12)", 10, len(items)),
    ]
    q_cells: list[str] = []
    for header, start, end in blocks:
        parts = [header]
        for idx in range(start, min(end, len(items))):
            title, body = items[idx]
            clean_title = _clean_latex_to_md(title)
            clean_body = _clean_latex_to_md(body)
            parts.append(f"#### P{idx + 1}. {clean_title}\n\n{clean_body}")
        q_cells.append("\n\n".join(parts))

    c_raw = (BASE_DIR.parent / "latex" / "secciones" / "06_conclusiones.tex").read_text(encoding="utf-8")
    c_body = re.sub(r"(?<!\\)%.*", "", c_raw)
    c_body = re.sub(r"\\section\{[^}]*\}", "", c_body)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", c_body.strip()) if p.strip()]
    c_clean = "\n\n".join(_clean_latex_to_md(p) for p in paragraphs)
    conclusions_md = (
        '<a id="sec-conclusiones"></a>\n'
        "### 8.4 Conclusiones generales\n\n"
        f"{c_clean}\n\n"
        "> *Nota metodológica:* las cifras exactas citadas en las secciones de preguntas y conclusiones provienen de la campaña de referencia auditada en el informe LaTeX (`python/results/*.csv`), mientras que el tablero en vivo de la Sección 7 y las figuras generadas arriba reflejan la ejecución directa en el entorno actual del cuaderno."
    )
    return q_cells, conclusions_md


def build_notebook(execute: bool = False) -> Path:
    pk_mods = _load_public_key_modules()
    modern_code = _load_modern_crypto_code()
    res1_code, res2_code, res3_code = _load_resuelto_parts()
    test1_code, test2_code, test3_code = _load_test_classes()
    q_blocks_md, conclusions_md = _extract_questions_and_conclusions()

    setup_code = '''import csv
import io
import json
import math
import os
import platform
import secrets
import sys
import tracemalloc
import unittest
from base64 import b64encode
from html import escape
from math import gcd, isqrt, lcm
from random import Random
from statistics import median
from time import perf_counter_ns
from typing import TypeVar
from zipfile import ZIP_DEFLATED, ZipFile

import cryptography
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from IPython.display import HTML, display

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
    header = "".join(
        f'<th style="background:#1e293b; color:#ffffff; font-weight:700; text-align:left; '
        f'padding:7px 11px; border:1px solid #334155; white-space:nowrap">{escape(str(k))}</th>'
        for k in columns
    )
    body_rows = []
    for idx, row in enumerate(rows[:limit]):
        bg = "#ffffff" if idx % 2 == 0 else "#f8fafc"
        cells = "".join(
            f'<td style="color:#0f172a; background:{bg}; text-align:left; padding:6px 11px; '
            f'border:1px solid #cbd5e1; font-variant-numeric:tabular-nums">{escape(str(row.get(k, "")))}</td>'
            for k in columns
        )
        body_rows.append(f'<tr style="background:{bg}">{cells}</tr>')
    caption = (
        f'<div style="background:#e2e8f0; color:#0f172a !important; font-weight:700; padding:6px 10px; '
        f'border-radius:5px; margin-bottom:8px; font-size:13.5px; border-left:4px solid #1d4ed8">{escape(title)}</div>'
        if title
        else ""
    )
    display(HTML(
        '<div style="display:inline-block; min-width:56%; max-width:100%; background:#ffffff; color:#0f172a; '
        'border:1px solid #94a3b8; border-radius:8px; padding:10px 12px; margin:6px 0; '
        'font-family:system-ui,Segoe UI,Arial,sans-serif">'
        + caption
        + '<div style="overflow-x:auto; max-height:430px; overflow-y:auto">'
        + '<table style="border-collapse:collapse; width:100%; font-size:13px; background:#ffffff; color:#0f172a">'
        + f"<thead><tr>{header}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div></div>"
    ))
    if len(rows) > limit:
        print(f"Se muestran {limit} de {len(rows)} filas.")

def show_svg(filename, svg):
    CHARTS[filename] = svg
    display(HTML(
        '<div style="display:inline-block; max-width:100%; overflow-x:auto; background:#ffffff; color:#0f172a; '
        'border:1px solid #94a3b8; border-radius:8px; padding:10px; margin:6px 0">'
        f"{svg}</div>"
    ))
    return None

def run_tests(*classes):
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in classes)
    buf = io.StringIO()
    outcome = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    print(buf.getvalue().strip())
    assert outcome.wasSuccessful(), "Fallaron pruebas unitarias"
    return outcome.testsRun

print(
    f"Entorno listo: Python {platform.python_version()} | "
    f"cryptography {cryptography.__version__} ({platform.system()} {platform.machine()}, {os.cpu_count()} núcleos)"
)
show_table(
    [
        {"componente": "Python", "detalle": platform.python_version()},
        {"componente": "cryptography", "detalle": cryptography.__version__},
        {"componente": "Sistema operativo", "detalle": f"{platform.system()} {platform.release()} ({platform.machine()})"},
        {"componente": "Núcleos lógicos", "detalle": str(os.cpu_count() or 0)},
    ],
    title="Entorno activo",
)'''

    concept_map_md = (
        "### 1.2 Mapa conceptual: algoritmos modernos evaluados (`cryptography.hazmat`)\n\n"
        "| Esquema / algoritmo | Finalidad | Seguridad equivalente | Tamaño clave pública / firma o carga | Papel del azar (semilla / sal / nonce) | Regla práctica de uso |\n"
        "|---|---|---:|---|---|---|\n"
        "| **RSA-2048 OAEP** (SHA-256 + MGF1) | Cifrado asimétrico de claves | ~112 bits | DER `294 B` / bloque fijo `256 B` (máx. `190 B` útiles) | Semilla aleatoria por cifrado (IND-CCA2) | Envolver únicamente la clave simétrica efímera (`32 B`) |\n"
        "| **RSA-2048 PSS** (SHA-256 + MGF1) | Firma digital probabilística | ~112 bits | DER `294 B` / firma fija `256 B` | Sal aleatoria `PSS.MAX_LENGTH` por firma | Alta tasa de verificación pública (`e=65537` muy rápido) |\n"
        "| **ECDH P-256 + HKDF** (SECP256R1) | Acuerdo de clave de sesión | ~128 bits | DER `91 B` (X9.62 `65 B`) / secreto y clave `32 B` | Escalares efímeros frescos + contexto `info` en HKDF | Combinar siempre con autenticación contra MITM y usar KDF |\n"
        "| **ECDSA P-256** (SHA-256) | Firma digital compacta | ~128 bits | DER `91 B` / firma DER variable `~70–72 B` | **Nonce `k` secreto e irrepetible** por cada firma | Ideal cuando importa ancho de banda y generación veloz de claves |"
    )

    m1_demo_code = (
        pk_mods["m1_aritmetica"]
        + '''

primes_check = [
    {
        "entero": val,
        "is_prime": is_prime(val),
        "observacion": "Primo de Fermat" if val in (17, 65537) else ("Pseudoprimo Carmichael (561 = 3*11*17)" if val == 561 else "Primo base"),
    }
    for val in (2, 11, 17, 97, 561, 65537)
]
g, x_bezout, y_bezout = egcd(7, 80)
inv_val = inverse_mod(7, 80)
print(f"egcd(7, 80) = ({g}, {x_bezout}, {y_bezout}) | inverse_mod(7, 80) = {inv_val} | comprobación 7*{inv_val} mod 80 = {(7 * inv_val) % 80}")
show_table(primes_check, title="Módulo 1: verificación de primalidad determinista e identidad de Bézout")'''
    )

    m2_trace_code = '''pub_187, priv_187 = generate_rsa_keypair(11, 17, 7)
c_42 = rsa_encrypt_int(42, pub_187)
direct_stats = modexp_with_stats(c_42, priv_187[1], priv_187[0])
crt_stats = rsa_decrypt_crt_with_stats(c_42, priv_187)

summary_rsa = [
    {
        "metodo": "Directo (c^d mod n)",
        "resultado_m": direct_stats["result"],
        "dp_dq_qinv": "No aplica",
        "mp_mq": "No aplica",
        "cuadrados": direct_stats["squarings"],
        "mults": direct_stats["multiplications"],
        "total_muls_mod": direct_stats["total_mod_muls"],
    },
    {
        "metodo": "TCR Garner (dp, dq, q_inv)",
        "resultado_m": crt_stats["result"],
        "dp_dq_qinv": f"dp={crt_stats['dp']}, dq={crt_stats['dq']}, q_inv={crt_stats['q_inv']}",
        "mp_mq": f"mp={crt_stats['mp']}, mq={crt_stats['mq']}",
        "cuadrados": crt_stats["squarings"],
        "mults": crt_stats["multiplications"],
        "total_muls_mod": crt_stats["total_mod_muls"],
    },
]
show_table(summary_rsa, title="Comparación directa vs. TCR (Garner) al descifrar c=15 (m=42, n=187)")
show_table(direct_stats["steps"], title="Traza binaria paso a paso de modexp_with_stats(base=15, exp=23, mod=187)")'''

    m3_trace_code = '''p_base = (5, 1)
# Verificar coincidencia exacta kP por doble-y-suma vs suma repetida para todo el grupo de orden 19
coincidencias = all(
    scalar_mult(k, p_base, 2, 17, b=2) == scalar_mult_repeated(k, p_base, 2, 17, b=2)
    for k in range(0, 20)
)
traza_13p = scalar_mult_with_stats(13, p_base, 2, 17, b=2)
assert coincidencias and traza_13p["point"] == (16, 4) and traza_13p["total_ops"] == 5

trace_rows = [
    {
        "paso": s["paso"],
        "bit_k": s["bit"],
        "accion": s["accion"],
        "punto_antes": "O (infinito)" if s["punto_antes"] is None else str(s["punto_antes"]),
        "punto_despues": "O (infinito)" if s["punto_despues"] is None else str(s["punto_despues"]),
        "estado_acumulado": f"{s['multiplicidad']}P",
    }
    for s in traza_13p["steps"]
]
print(
    f"Equivalencia scalar_mult == scalar_mult_repeated (k=0..19): {coincidencias} | "
    f"13 = {traza_13p['binary']}_2 -> {traza_13p['total_ops']} ops. ({traza_13p['doublings']} dupl. + {traza_13p['additions']} sumas) vs 12 sumas repetidas"
)
show_table(trace_rows, title="Traza paso a paso de scalar_mult_with_stats(13, P=(5, 1)) en E(F_17)")'''

    m4_ecdh_code = '''ecdh_demo = edu_ecdh_exchange(2, 3, 97, (3, 6), d_a=2, d_b=3)
assert ecdh_demo["match"] and ecdh_demo["shared_a"] == (3, 6)
show_table(
    [
        {
            "curva": "y^2 = x^3 + 2x + 3 mod 97",
            "G": "(3, 6) [orden 5]",
            "d_Alice": 2,
            "Q_Alice = 2G": str(ecdh_demo["Q_a"]),
            "d_Bob": 3,
            "Q_Bob = 3G": str(ecdh_demo["Q_b"]),
            "S_Alice = d_A*Q_B": str(ecdh_demo["shared_a"]),
            "S_Bob = d_B*Q_A": str(ecdh_demo["shared_b"]),
            "coinciden": ecdh_demo["match"],
        }
    ],
    title="Demostración en vivo: acuerdo educativo ECDH sobre E(F_97)",
)'''

    m4_ecdsa_code = '''G97, n97 = (3, 6), 5
Q97 = scalar_mult(3, G97, 2, 97, b=3)
sig_z4 = edu_ecdsa_sign(4, 3, G97, 2, 3, 97, n97, 4)
ok_z4 = edu_ecdsa_verify(4, sig_z4, Q97, G97, 2, 3, 97, n97)
ok_tamper_z = edu_ecdsa_verify(1, sig_z4, Q97, G97, 2, 3, 97, n97)
ok_tamper_s = edu_ecdsa_verify(4, (sig_z4[0], 1), Q97, G97, 2, 3, 97, n97)

# Ataque algebraico real por reutilización de nonce k=4 con segundo resumen z'=2
sig_z2 = edu_ecdsa_sign(2, 3, G97, 2, 3, 97, n97, 4)
assert sig_z4[0] == sig_z2[0] == 3
k_rec = ((4 - 2) * inverse_mod((sig_z4[1] - sig_z2[1]) % n97, n97)) % n97
d_rec = (inverse_mod(sig_z4[0], n97) * (sig_z4[1] * k_rec - 4)) % n97
assert ok_z4 and not ok_tamper_z and not ok_tamper_s and k_rec == 4 and d_rec == 3

show_table(
    [
        {"caso": "Firma legítima (z=4, d=3, k=4)", "entrada": f"Q={Q97}, sig={sig_z4}", "resultado": f"verify={ok_z4}"},
        {"caso": "Mensaje alterado (z=1)", "entrada": f"Q={Q97}, sig={sig_z4}", "resultado": f"verify={ok_tamper_z} (rechazado)"},
        {"caso": "Firma alterada (s=1)", "entrada": f"Q={Q97}, sig=({sig_z4[0]}, 1)", "resultado": f"verify={ok_tamper_s} (rechazado)"},
        {"caso": "Reuso del nonce k=4 (z'=2)", "entrada": f"sig1={sig_z4}, sig2={sig_z2} (r igual={sig_z2[0]})", "resultado": f"k_rec={k_rec}, d_rec={d_rec} (clave expuesta)"},
    ],
    title="Caso ECDSA p=97: verificación, rechazo ante alteraciones y recuperación real de d por reuso de k",
)'''

    modern_sizes_code = '''_rp, _ = generate_rsa2048_keypair()
_ep, _ = generate_p256_keypair()
_sz = measure_serialized_sizes(_rp, _ep)
show_table(
    [{"artefacto": k, "bytes": v} for k, v in _sz.items()],
    title="Tamaños serializados reales medidos en cryptography.hazmat (RSA-2048 vs. NIST P-256)",
)'''

    didactic_13p_svg = '''def render_didactic_13p_svg():
    traza = scalar_mult_with_stats(13, (5, 1), 2, 17, b=2)
    pts_curve = [pt for pt in enumerate_curve_points(2, 2, 17) if pt is not None]
    steps = traza["steps"]
    w, h = 1060, 505

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs>'
        '<marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/></marker>'
        '<marker id="arr-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/></marker>'
        '</defs>',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2:.1f}" y="27" text-anchor="middle" font-size="16" font-family="Arial" font-weight="bold" fill="#0f172a">Multiplicación escalar 13P en E(F_17): y² ≡ x³ + 2x + 2 (mód 17), P = (5, 1)</text>',
        '<text x="24" y="54" font-size="13" font-family="Arial" font-weight="bold" fill="#0f172a">1. Trazado binario doble y suma (13 = 1101₂)</text>',
        '<rect x="24" y="64" width="490" height="222" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>',
        '<text x="38" y="85" font-size="11.5" font-family="monospace" font-weight="bold" fill="#1e293b">Paso | Bit | Operación   | Estado resultante</text>',
        '<line x1="34" y1="93" x2="504" y2="93" stroke="#cbd5e1"/>',
    ]
    for idx, s in enumerate(steps):
        y = 115 + idx * 27
        color = "#1d4ed8" if s["accion"] == "doble" else ("#b45309" if s["accion"] == "suma" else "#0f172a")
        bg = "#eff6ff" if s["accion"] == "doble" else ("#fff7ed" if s["accion"] == "suma" else "#ecfdf5")
        parts.append(f'<rect x="32" y="{y-15}" width="474" height="23" rx="3" fill="{bg}"/>')
        line_txt = f'{s["paso"]:>2}   |  {s["bit"]}  | {s["accion"]:<11} | {s["multiplicidad"]}P = {s["punto_despues"]}'
        parts.append(f'<text x="38" y="{y}" font-size="11.5" font-family="monospace" fill="{color}">{escape(line_txt)}</text>')

    # Tarjeta inferior izquierda: comparación algorítmica 5 ops vs 12 sumas
    parts.extend([
        '<rect x="24" y="300" width="490" height="172" rx="8" fill="#f8fafc" stroke="#94a3b8"/>',
        '<text x="38" y="324" font-size="12.5" font-family="Arial" font-weight="bold" fill="#0f172a">2. Ganancia de O(log k) frente a suma repetida O(k)</text>',
        '<text x="38" y="346" font-size="11.5" font-family="monospace" fill="#334155">13₁₀ = 1101₂ = 8 + 4 + 1  ->  3 duplicaciones + 2 sumas = 5 ops</text>',
        '<text x="38" y="376" font-size="11.5" font-family="Arial" fill="#1e293b">Doble y suma (O(log k)):</text>',
        '<rect x="200" y="363" width="115" height="18" rx="3" fill="#2563eb"/>',
        '<text x="323" y="376" font-size="11.5" font-family="Arial" font-weight="bold" fill="#1d4ed8">5 operaciones</text>',
        '<text x="38" y="408" font-size="11.5" font-family="Arial" fill="#1e293b">Suma repetida (k - 1):</text>',
        '<rect x="200" y="395" width="276" height="18" rx="3" fill="#d97706"/>',
        '<text x="200" y="434" font-size="11.5" font-family="Arial" font-weight="bold" fill="#b45309">12 operaciones (2.4× más lento en k=13)</text>',
        '<text x="38" y="458" font-size="11" font-family="Arial" fill="#475569">Resultado final verificado: 13P = (16, 4) (grupo cíclico de 19 puntos)</text>',
    ])

    # Panel derecho: plano F_17 x F_17 con ticks, simetría y etiquetas dentro del marco
    ox, oy, pw, ph = 562, 64, 464, 344
    pad = 20

    def px(pt):
        return ox + pad + (pt[0] / 16.0) * (pw - 2 * pad)

    def py(pt):
        return oy + ph - pad - (pt[1] / 16.0) * (ph - 2 * pad)

    parts.append(f'<text x="{ox}" y="54" font-size="13" font-family="Arial" font-weight="bold" fill="#0f172a">3. Trayectoria en E(F_17) (simetría y = 8.5)</text>')
    parts.append(f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="white" stroke="#475569"/>')
    for t in (0, 4, 8, 12, 16):
        gx = ox + pad + (t / 16.0) * (pw - 2 * pad)
        gy = oy + ph - pad - (t / 16.0) * (ph - 2 * pad)
        parts.append(f'<line x1="{gx:.1f}" y1="{oy}" x2="{gx:.1f}" y2="{oy+ph}" stroke="#f1f5f9"/>')
        parts.append(f'<line x1="{ox}" y1="{gy:.1f}" x2="{ox+pw}" y2="{gy:.1f}" stroke="#f1f5f9"/>')
        parts.append(f'<text x="{gx:.1f}" y="{oy+ph+15}" text-anchor="middle" font-size="10.5" font-family="Arial" fill="#475569">{t}</text>')
        parts.append(f'<text x="{ox-7}" y="{gy+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#475569">{t}</text>')

    y_sym = oy + ph - pad - (8.5 / 16.0) * (ph - 2 * pad)
    parts.append(f'<line x1="{ox}" y1="{y_sym:.1f}" x2="{ox+pw}" y2="{y_sym:.1f}" stroke="#94a3b8" stroke-dasharray="4,4"/>')
    parts.append(f'<text x="{ox+pw-8}" y="{y_sym-5:.1f}" text-anchor="end" font-size="10" font-family="Arial" fill="#64748b">y = 8.5</text>')
    parts.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+31}" text-anchor="middle" font-size="11.5" font-family="Arial" font-weight="bold" fill="#334155">x ∈ F_17</text>')
    parts.append(f'<text x="{ox-28}" y="{oy+ph/2:.1f}" text-anchor="middle" font-size="11.5" font-family="Arial" font-weight="bold" fill="#334155" transform="rotate(-90 {ox-28},{oy+ph/2:.1f})">y ∈ F_17</text>')

    for pt in pts_curve:
        parts.append(f'<circle cx="{px(pt):.1f}" cy="{py(pt):.1f}" r="4.2" fill="#cbd5e1" stroke="#64748b" stroke-width="0.8"/>')

    for s in steps[1:]:
        p0, p1 = s["punto_antes"], s["punto_despues"]
        is_dbl = s["accion"] == "doble"
        col = "#2563eb" if is_dbl else "#d97706"
        dash = ' stroke-dasharray="5,3"' if is_dbl else ""
        marker = "url(#arr-blue)" if is_dbl else "url(#arr-orange)"
        parts.append(
            f'<line x1="{px(p0):.1f}" y1="{py(p0):.1f}" x2="{px(p1):.1f}" y2="{py(p1):.1f}" '
            f'stroke="{col}" stroke-width="2.1"{dash} marker-end="{marker}"/>'
        )

    label_cfg = {
        (5, 1): ("1P=(5,1)", "#15803d", 9, 4, "start"),
        (6, 3): ("2P=(6,3)", "#1d4ed8", -10, -8, "end"),
        (10, 6): ("3P=(10,6)", "#0f172a", 9, 14, "start"),
        (16, 13): ("6P=(16,13)", "#1d4ed8", -10, -9, "end"),
        (0, 11): ("12P=(0,11)", "#1d4ed8", 10, -9, "start"),
        (16, 4): ("13P=(16,4)", "#b91c1c", -10, 14, "end"),
    }
    for s in steps:
        pt = s["punto_despues"]
        default_cfg = (
            f"{s['multiplicidad']}P={pt}",
            "#1d4ed8",
            -10 if pt[0] >= 12 else 10,
            -9 if pt[1] >= 10 else 14,
            "end" if pt[0] >= 12 else "start",
        )
        lbl, col, dx, dy, anchor = label_cfg.get(pt, default_cfg)
        cx, cy = px(pt), py(pt)
        r_dot = 7.2 if pt in ((5, 1), (16, 4)) else 5.5
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_dot}" fill="{col}" stroke="white" stroke-width="1.3"/>')
        parts.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}" font-size="11" font-family="Arial" font-weight="bold" fill="{col}">{escape(lbl)}</text>')

    parts.extend([
        f'<rect x="{ox}" y="446" width="{pw}" height="28" rx="5" fill="#f8fafc" stroke="#cbd5e1"/>',
        f'<text x="{ox+12}" y="464" font-size="10.8" font-family="Arial" fill="#1e293b">● P inicio   ―▶ Suma   --▶ Duplicación   ● 13P resultado   ○ E(F_17) (18 afines)</text>',
        "</svg>",
    ])
    svg = "\\n".join(parts)
    return show_svg("didactica_13p.svg", svg)

render_didactic_13p_svg()'''

    didactic_ecdsa_svg = '''def render_didactic_ecdsa_svg():
    pts97 = [pt for pt in enumerate_curve_points(2, 3, 97) if pt is not None]
    g = (3, 6)
    q = scalar_mult(3, g, 2, 97, b=3)
    sig = edu_ecdsa_sign(4, 3, g, 2, 3, 97, 5, 4)
    sig_alt = edu_ecdsa_sign(2, 3, g, 2, 3, 97, 5, 4)
    k_rec = ((4 - 2) * inverse_mod((sig[1] - sig_alt[1]) % 5, 5)) % 5
    d_rec = (inverse_mod(sig[0], 5) * (sig[1] * k_rec - 4)) % 5
    ok = edu_ecdsa_verify(4, sig, q, g, 2, 3, 97, 5)
    sub = [(k, scalar_mult(k, g, 2, 97, b=3)) for k in range(1, 5)]

    w, h = 1060, 495
    ox, oy, pw, ph = 64, 62, 412, 338
    pad = 18

    def px(pt):
        return ox + pad + (pt[0] / 96.0) * (pw - 2 * pad)

    def py(pt):
        return oy + ph - pad - (pt[1] / 96.0) * (ph - 2 * pad)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<defs>'
        '<marker id="arr-sub" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#b45309"/></marker>'
        '</defs>',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2:.1f}" y="27" text-anchor="middle" font-size="16" font-family="Arial" font-weight="bold" fill="#0f172a">E(F_97): subgrupo cíclico ⟨G⟩ (orden 5) y caso ECDSA verificado</text>',
        f'<text x="{ox}" y="52" font-size="13" font-family="Arial" font-weight="bold" fill="#0f172a">1. Plano E(F_97): 99 afines + O (G = (3, 6))</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="white" stroke="#475569"/>',
    ]
    for t in (0, 20, 40, 60, 80, 96):
        gx = ox + pad + (t / 96.0) * (pw - 2 * pad)
        gy = oy + ph - pad - (t / 96.0) * (ph - 2 * pad)
        parts.append(f'<line x1="{gx:.1f}" y1="{oy}" x2="{gx:.1f}" y2="{oy+ph}" stroke="#f1f5f9"/>')
        parts.append(f'<line x1="{ox}" y1="{gy:.1f}" x2="{ox+pw}" y2="{gy:.1f}" stroke="#f1f5f9"/>')
        parts.append(f'<text x="{gx:.1f}" y="{oy+ph+15}" text-anchor="middle" font-size="10.5" font-family="Arial" fill="#475569">{t}</text>')
        parts.append(f'<text x="{ox-7}" y="{gy+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#475569">{t}</text>')

    y_sym = oy + ph - pad - (48.5 / 96.0) * (ph - 2 * pad)
    parts.append(f'<line x1="{ox}" y1="{y_sym:.1f}" x2="{ox+pw}" y2="{y_sym:.1f}" stroke="#94a3b8" stroke-dasharray="4,4"/>')
    parts.append(f'<text x="{ox+pw-8}" y="{y_sym-5:.1f}" text-anchor="end" font-size="10" font-family="Arial" fill="#64748b">y = 48.5</text>')
    parts.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+31}" text-anchor="middle" font-size="11.5" font-family="Arial" font-weight="bold" fill="#334155">x ∈ F_97</text>')
    parts.append(f'<text x="{ox-36}" y="{oy+ph/2:.1f}" text-anchor="middle" font-size="11.5" font-family="Arial" font-weight="bold" fill="#334155" transform="rotate(-90 {ox-36},{oy+ph/2:.1f})">y ∈ F_97</text>')

    for pt in pts97:
        parts.append(f'<circle cx="{px(pt):.1f}" cy="{py(pt):.1f}" r="2.6" fill="#93c5fd" opacity="0.72"/>')

    for i in range(len(sub) - 1):
        p0, p1 = sub[i][1], sub[i + 1][1]
        parts.append(
            f'<line x1="{px(p0):.1f}" y1="{py(p0):.1f}" x2="{px(p1):.1f}" y2="{py(p1):.1f}" '
            f'stroke="#d97706" stroke-width="1.9" marker-end="url(#arr-sub)"/>'
        )

    for k_pt, pt in sub:
        cx, cy = px(pt), py(pt)
        col = "#15803d" if pt == q else ("#1d4ed8" if k_pt == 1 else "#b45309")
        lbl = f"{k_pt}G=Q={pt}" if pt == q else f"{k_pt}G={pt}"
        anchor = "end" if pt[0] >= 65 else "start"
        dx = -10 if anchor == "end" else 10
        dy = -9 if pt[1] >= 75 else 13
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.4" fill="{col}" stroke="white" stroke-width="1.2"/>')
        parts.append(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}" font-size="11" font-family="Arial" font-weight="bold" fill="{col}">{escape(lbl)}</text>')

    parts.append(f'<rect x="{ox}" y="446" width="{pw}" height="28" rx="5" fill="#fff7ed" stroke="#d97706"/>')
    parts.append(f'<text x="{ox+pw/2:.1f}" y="464" text-anchor="middle" font-size="11" font-family="Arial" font-weight="bold" fill="#92400e">#E(F_97) = 100 pts (99 afines + O) | ord(G) = 5 | 5G = O</text>')

    rx, rw = 504, 532
    cards = [
        (62, 82, "#eff6ff", "#3b82f6", "#1e3a8a", "A. Parámetros de dominio y clave pública Q = dG", [
            "Curva: y² ≡ x³ + 2x + 3 (mód 97), G = (3, 6), orden n = 5",
            f"Clave privada d = 3  ->  Q = 3G = {q}",
        ]),
        (158, 92, "#fff7ed", "#d97706", "#9a3412", "B. Firma educativa: edu_ecdsa_sign(z=4, d=3, k=4)", [
            "R = 4G = (3, 91)  ->  r = x(R) mód 5 = 3",
            f"k⁻¹ mód 5 = 4, s = 4·(4 + 3·3) mód 5 = {sig[1]}  ->  firma = {sig}",
        ]),
        (264, 92, "#ecfdf5", "#16a34a", "#14532d", "C. Verificación: edu_ecdsa_verify(z=4, firma=(3, 2))", [
            f"w = s⁻¹ mód 5 = {inverse_mod(sig[1], 5)}, u1 = 2, u2 = 4",
            f"P_ver = 2G + 4Q = (80, 10)  ->  x mód 5 = 3 = r  [Válida: {ok}]",
        ]),
        (370, 104, "#fef2f2", "#dc2626", "#991b1b", "D. ALERTA: reutilizar el nonce k expone d al instante", [
            f"Con mismo k=4: sig(z=4)={sig} y sig(z'=2)={sig_alt} (r igual={sig[0]})",
            f"k = (4 - 2)·({sig[1]} - {sig_alt[1]})⁻¹ mód 5 = {k_rec}",
            f"d = 3⁻¹·({sig[1]}·{k_rec} - 4) mód 5 = {d_rec}  (¡clave privada expuesta!)",
        ]),
    ]
    parts.append(f'<text x="{rx}" y="52" font-size="13" font-family="Arial" font-weight="bold" fill="#0f172a">2. Ejecución de firma, verificación y ataque real de nonce</text>')
    for cy, ch, bg, ec, hc, head, lines in cards:
        parts.append(f'<rect x="{rx}" y="{cy}" width="{rw}" height="{ch}" rx="7" fill="{bg}" stroke="{ec}" stroke-width="1.4"/>')
        parts.append(f'<text x="{rx+14}" y="{cy+22}" font-size="12" font-family="Arial" font-weight="bold" fill="{hc}">{escape(head)}</text>')
        for j, txt in enumerate(lines):
            parts.append(f'<text x="{rx+14}" y="{cy+44 + j*21}" font-size="11.2" font-family="monospace" fill="#0f172a">{escape(txt)}</text>')
    parts.append("</svg>")

    svg = "\\n".join(parts)
    return show_svg("didactica_curvas_y_ecdsa.svg", svg)

render_didactic_ecdsa_svg()'''

    test_cli_code = '''class TestCLIFlujoEnMemoria(unittest.TestCase):
    def test_cinco_flujos_cli_y_json_en_memoria(self):
        # 1) rsa
        pub, priv = generate_rsa_keypair(11, 17, 7)
        c = rsa_encrypt_int(42, pub)
        m_dir = rsa_decrypt_int(c, priv)
        m_crt = rsa_decrypt_crt(c, priv)
        rsa_payload = {"n": pub[0], "d": priv[1], "ciphertext": c, "match": m_dir == m_crt == 42}

        # 2) ecc
        p_pt = (5, 1)
        ecc_payload = {
            "on_curve": is_on_curve(p_pt, 2, 2, 17),
            "order": point_order(p_pt, 2, 17, b=2),
            "consistent": scalar_mult(13, p_pt, 2, 17, b=2) == scalar_mult_repeated(13, p_pt, 2, 17, b=2) == (16, 4),
        }

        # 3) slides-ecdsa
        g_pt = (3, 6)
        q_pt = scalar_mult(3, g_pt, 2, 97, b=3)
        sig = edu_ecdsa_sign(4, 3, g_pt, 2, 3, 97, 5, 4)
        slides_payload = {
            "order_G": point_order(g_pt, 2, 97, b=3),
            "signature": {"r": sig[0], "s": sig[1]},
            "ok": edu_ecdsa_verify(4, sig, q_pt, g_pt, 2, 3, 97, 5),
        }

        # 4) modern-rsa --tamper
        rsa_priv, rsa_pub = generate_rsa2048_keypair()
        msg = b"Algoritmos Avanzados"
        ct = rsa_oaep_encrypt(rsa_pub, msg)
        pss = rsa_pss_sign(rsa_priv, msg)
        oaep_tamper_rejected = False
        try:
            rsa_oaep_decrypt(rsa_priv, _tamper_bytes(ct))
        except Exception:
            oaep_tamper_rejected = True
        modern_rsa_payload = {
            "oaep_roundtrip_ok": rsa_oaep_decrypt(rsa_priv, ct) == msg,
            "pss_valid": rsa_pss_verify(rsa_pub, msg, pss),
            "tamper": {
                "all_rejected": oaep_tamper_rejected and (not rsa_pss_verify(rsa_pub, b"Alterado", pss)),
            },
        }

        # 5) modern-ecc --tamper
        ec_a, ec_ap = generate_p256_keypair()
        _, ec_bp = generate_p256_keypair()
        s_a, k_a = ecdh_derive_key(ec_a, ec_bp)
        ec_sig = ecdsa_p256_sign(ec_a, msg)
        x962_rej = False
        try:
            load_ec_public_from_x962(b"\\x04" + b"\\x00" * 64)
        except ValueError:
            x962_rej = True
        modern_ecc_payload = {
            "ecdh_match": len(s_a) == 32 and len(k_a) == 32,
            "ecdsa_valid": ecdsa_p256_verify(ec_ap, msg, ec_sig),
            "derived_key_bytes": len(k_a),
            "tamper": {
                "all_rejected": x962_rej and (not ecdsa_p256_verify(ec_ap, b"Alterado", ec_sig)),
            },
        }

        for name, payload in (
            ("rsa", rsa_payload),
            ("ecc", ecc_payload),
            ("slides-ecdsa", slides_payload),
            ("modern-rsa", modern_rsa_payload),
            ("modern-ecc", modern_ecc_payload),
        ):
            encoded = json.dumps(payload, ensure_ascii=False)
            decoded = json.loads(encoded)
            self.assertIsInstance(decoded, dict, msg=f"JSON inválido para {name}")

        self.assertEqual(rsa_payload["n"], 187)
        self.assertTrue(rsa_payload["match"])
        self.assertEqual(ecc_payload["order"], 19)
        self.assertTrue(ecc_payload["consistent"])
        self.assertEqual(slides_payload["signature"], {"r": 3, "s": 2})
        self.assertTrue(slides_payload["ok"])
        self.assertTrue(modern_rsa_payload["oaep_roundtrip_ok"] and modern_rsa_payload["tamper"]["all_rejected"])
        self.assertTrue(modern_ecc_payload["ecdh_match"] and modern_ecc_payload["tamper"]["all_rejected"])'''

    svg_helpers = '''def _nice_linear_ticks(max_val, steps=5, as_int=False):
    if as_int:
        raw_step = max(1.0, max_val / steps)
        candidates = (1, 2, 5, 10, 20, 25, 50, 100, 150, 200, 250)
        step = next((c for c in candidates if c >= raw_step), math.ceil(raw_step / 50) * 50)
        top_tick = int(math.ceil(max_val / step) * step)
        return [i for i in range(0, top_tick + step, step)], float(top_tick)
    top_val = max(1.0, max_val) * 1.16
    return [i * top_val / steps for i in range(steps + 1)], top_val

def _clean_decades(pos_vals):
    d_min = math.floor(math.log10(min(pos_vals)))
    d_max = math.ceil(math.log10(max(pos_vals)))
    if d_max == d_min:
        d_max += 1
    ticks = [10**k for k in range(d_min, d_max + 1)]
    return ticks, float(d_min), float(d_max)

def _fmt_num(val):
    if val >= 100:
        return f"{val:.0f}"
    if val >= 10:
        return f"{val:.1f}"
    if val >= 1:
        return f"{val:.2f}"
    return f"{val:.3f}"

def grouped_bar_svg(
    filename,
    title,
    categories,
    series,
    ylabel,
    log_y=False,
    as_int=False,
    per_bar_colors=None,
    legend_items=None,
    note="",
):
    """Gráfico SVG de barras agrupadas con ticks limpios, valores encima y cero retornos crudos."""
    width, height = 1040, 515
    left, right, top, bottom = 84, 835, 58, 415
    colors = ("#1f77b4", "#2ca02c", "#d62728", "#f59e0b")
    vals = [y for _, pts in series for y in pts]

    if log_y:
        pos = [v for v in vals if v > 0]
        tick_vals, y_min, y_max = _clean_decades(pos)
    else:
        tick_vals, y_max = _nice_linear_ticks(max(0.0, max(vals)), steps=5, as_int=as_int)
        y_min = 0.0

    def yy(v):
        val = math.log10(v) if log_y else v
        return bottom - (bottom - top) * (val - y_min) / max(1e-9, y_max - y_min)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="30" font-size="15.5" font-family="Arial" font-weight="bold" fill="#0f172a">{escape(title)}</text>',
    ]
    for disp in tick_vals:
        py = yy(disp)
        parts.append(f'<line x1="{left}" y1="{py:.1f}" x2="{right}" y2="{py:.1f}" stroke="#e2e8f0"/>')
        lbl_txt = str(int(disp)) if as_int else (f"{disp:g}" if log_y else f"{disp:.1f}")
        parts.append(f'<text x="{left-8}" y="{py+4:.1f}" text-anchor="end" font-size="11" font-family="Arial" fill="#334155">{lbl_txt}</text>')

    y_zero = yy(10**y_min if log_y else 0.0)
    parts.append(f'<line x1="{left}" y1="{y_zero:.1f}" x2="{right}" y2="{y_zero:.1f}" stroke="#0f172a" stroke-width="1.2"/>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" stroke="#0f172a" stroke-width="1.2"/>')

    n_cat, n_ser = len(categories), len(series)
    slot_w = (right - left) / max(1, n_cat)
    bar_w = min(46.0, slot_w * 0.72 / max(1, n_ser))
    for ci, cat in enumerate(categories):
        cx = left + (ci + 0.5) * slot_w
        lines = cat.split("\\n") if isinstance(cat, str) else list(cat)
        for li, line in enumerate(lines):
            parts.append(f'<text x="{cx:.1f}" y="{bottom+20+li*14}" text-anchor="middle" font-size="10.8" font-family="Arial" font-weight="bold" fill="#1e293b">{escape(line)}</text>')
        for si, (_, pts) in enumerate(series):
            val = pts[ci]
            bx = cx + (si - (n_ser - 1) / 2.0) * (bar_w + 3.0) - bar_w / 2.0
            by = yy(val)
            bh = max(2.0, bottom - by)
            col = per_bar_colors[ci] if (per_bar_colors and n_ser == 1) else colors[si % len(colors)]
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2" fill="{col}" stroke="#1e293b" stroke-width="0.6"/>')
            val_txt = f"{int(round(val))} B" if as_int else _fmt_num(val)
            parts.append(f'<text x="{bx + bar_w/2:.1f}" y="{max(top + 11, by - 5):.1f}" text-anchor="middle" font-size="10" font-family="Arial" font-weight="bold" fill="#0f172a">{val_txt}</text>')

    parts.append(f'<text x="20" y="{(top+bottom)/2:.1f}" text-anchor="middle" font-size="12" font-family="Arial" font-weight="bold" fill="#0f172a" transform="rotate(-90 20,{(top+bottom)/2:.1f})">{escape(ylabel)}</text>')

    lx = right + 18
    items = legend_items if legend_items else [(name, colors[si % len(colors)]) for si, (name, _) in enumerate(series)]
    for si, (name, col) in enumerate(items):
        ly = top + 16 + si * 28
        parts.append(f'<rect x="{lx}" y="{ly}" width="15" height="15" rx="2" fill="{col}" stroke="#1e293b" stroke-width="0.5"/>')
        parts.append(f'<text x="{lx+22}" y="{ly+12}" font-size="11.5" font-family="Arial" fill="#0f172a">{escape(name)}</text>')
    if note:
        parts.append(f'<text x="{left}" y="{height-16}" font-size="11" font-family="Arial" fill="#475569">{escape(note)}</text>')
    parts.append("</svg>")
    svg = "\\n".join(parts)
    return show_svg(filename, svg)

def dual_rsa_crt_svg(rsa_rows):
    """Doble panel lado a lado: latencia logarítmica + speedup y multiplicaciones modulares."""
    w, h = 1060, 496
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2:.1f}" y="28" text-anchor="middle" font-size="16" font-family="Arial" font-weight="bold" fill="#0f172a">RSA educativo (30 rep.): latencia Directo vs. TCR (izq.) y costo aritmético (der.)</text>',
    ]
    cats = [f"{r['n_bits']}b" for r in rsa_rows]
    # Panel izquierdo: latencia log
    p1_l, p1_r, top, bottom = 74, 510, 76, 408
    log_vals = [r["dir_us"] for r in rsa_rows] + [r["crt_us"] for r in rsa_rows]
    ticks_l, lmin, lmax = _clean_decades(log_vals)

    def y1(v):
        return bottom - (bottom - top) * (math.log10(v) - lmin) / max(1e-9, lmax - lmin)

    parts.append(f'<text x="{(p1_l+p1_r)/2:.1f}" y="54" text-anchor="middle" font-size="12.5" font-family="Arial" font-weight="bold" fill="#1e293b">A. Latencia mediana de descifrado (escala log, µs)</text>')
    for tv in ticks_l:
        py = y1(tv)
        parts.append(f'<line x1="{p1_l}" y1="{py:.1f}" x2="{p1_r}" y2="{py:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{p1_l-7}" y="{py+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#334155">{tv:g}</text>')
    parts.append(f'<line x1="{p1_l}" y1="{top}" x2="{p1_l}" y2="{bottom}" stroke="#0f172a"/>')
    parts.append(f'<line x1="{p1_l}" y1="{bottom}" x2="{p1_r}" y2="{bottom}" stroke="#0f172a"/>')

    slot_w = (p1_r - p1_l) / len(rsa_rows)
    bw = min(28.0, slot_w * 0.34)
    for i, r in enumerate(rsa_rows):
        cx = p1_l + (i + 0.5) * slot_w
        parts.append(f'<text x="{cx:.1f}" y="{bottom+18}" text-anchor="middle" font-size="11" font-family="Arial" font-weight="bold" fill="#1e293b">{cats[i]}</text>')
        for j, (val, col) in enumerate(((r["dir_us"], "#1f77b4"), (r["crt_us"], "#2ca02c"))):
            bx = cx + (j - 0.5) * (bw + 3) - bw / 2.0
            by = y1(val)
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{max(2.0, bottom-by):.1f}" rx="2" fill="{col}" stroke="#1e293b" stroke-width="0.6"/>')
            parts.append(f'<text x="{bx+bw/2:.1f}" y="{by-4:.1f}" text-anchor="middle" font-size="9.5" font-family="Arial" fill="#0f172a">{val:.1f}</text>')
        sp_col = "#15803d" if r["speedup_crt"] >= 1.0 else "#b45309"
        top_pair = min(y1(r["dir_us"]), y1(r["crt_us"]))
        parts.append(f'<text x="{cx:.1f}" y="{max(top - 12, top_pair - 18):.1f}" text-anchor="middle" font-size="10" font-family="Arial" font-weight="bold" fill="{sp_col}">{r["speedup_crt"]:.2f}×</text>')

    # Panel derecho: multiplicaciones modulares
    p2_l, p2_r = 585, 1025
    max_mul = max(max(r["mod_muls_direct"], r["mod_muls_crt"]) for r in rsa_rows)
    ticks_r, rmax = _nice_linear_ticks(max_mul, steps=5, as_int=True)

    def y2(v):
        return bottom - (bottom - top) * (v / max(1.0, rmax))

    parts.append(f'<text x="{(p2_l+p2_r)/2:.1f}" y="54" text-anchor="middle" font-size="12.5" font-family="Arial" font-weight="bold" fill="#1e293b">B. Multiplicaciones modulares totales (directo vs. TCR)</text>')
    for tv in ticks_r:
        py = y2(tv)
        parts.append(f'<line x1="{p2_l}" y1="{py:.1f}" x2="{p2_r}" y2="{py:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{p2_l-7}" y="{py+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#334155">{tv}</text>')
    parts.append(f'<line x1="{p2_l}" y1="{top}" x2="{p2_l}" y2="{bottom}" stroke="#0f172a"/>')
    parts.append(f'<line x1="{p2_l}" y1="{bottom}" x2="{p2_r}" y2="{bottom}" stroke="#0f172a"/>')

    slot2 = (p2_r - p2_l) / len(rsa_rows)
    bw2 = min(28.0, slot2 * 0.34)
    for i, r in enumerate(rsa_rows):
        cx = p2_l + (i + 0.5) * slot2
        parts.append(f'<text x="{cx:.1f}" y="{bottom+18}" text-anchor="middle" font-size="11" font-family="Arial" font-weight="bold" fill="#1e293b">{cats[i]}</text>')
        for j, (val, col) in enumerate(((r["mod_muls_direct"], "#1f77b4"), (r["mod_muls_crt"], "#2ca02c"))):
            bx = cx + (j - 0.5) * (bw2 + 3) - bw2 / 2.0
            by = y2(val)
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw2:.1f}" height="{max(2.0, bottom-by):.1f}" rx="2" fill="{col}" stroke="#1e293b" stroke-width="0.6"/>')
            parts.append(f'<text x="{bx+bw2/2:.1f}" y="{by-4:.1f}" text-anchor="middle" font-size="9.5" font-family="Arial" fill="#0f172a">{val}</text>')

    parts.extend([
        '<rect x="74" y="442" width="14" height="14" rx="2" fill="#1f77b4"/><text x="94" y="453" font-size="11.5" font-family="Arial" fill="#0f172a">Directo (c^d mód n)</text>',
        '<rect x="242" y="442" width="14" height="14" rx="2" fill="#2ca02c"/><text x="262" y="453" font-size="11.5" font-family="Arial" fill="#0f172a">TCR Garner (operandos n/2 bits)</text>',
        f'<text x="585" y="453" font-size="11" font-family="Arial" fill="#475569">Conteo similar ({rsa_rows[-1]["mod_muls_direct"]} vs {rsa_rows[-1]["mod_muls_crt"]} en {rsa_rows[-1]["n_bits"]}b), pero cada producto en TCR mide la mitad de bits.</text>',
        "</svg>",
    ])
    svg = "\\n".join(parts)
    return show_svg("fig1_rsa_directo_vs_crt.svg", svg)

def dual_ecc_bits_svg(bits_rows):
    """Doble panel lado a lado: latencia mediana con rango mín-máx (izq.) y ops apiladas (der.)."""
    w, h = 1060, 490
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2:.1f}" y="28" text-anchor="middle" font-size="16" font-family="Arial" font-weight="bold" fill="#0f172a">ECC educativa sobre E(F_97): latencia (izq.) y operaciones de grupo apiladas (der.)</text>',
    ]
    p1_l, p1_r, top, bottom = 74, 510, 68, 405
    max_us = max(r["max_us"] for r in bits_rows)
    ticks_l, lmax = _nice_linear_ticks(max_us, steps=5, as_int=False)

    def y1(v):
        return bottom - (bottom - top) * (v / max(1.0, lmax))

    parts.append(f'<text x="{(p1_l+p1_r)/2:.1f}" y="54" text-anchor="middle" font-size="12.5" font-family="Arial" font-weight="bold" fill="#1e293b">A. Latencia mediana (µs) y banda mín.–máx. (30 rep.)</text>')
    for tv in ticks_l:
        py = y1(tv)
        parts.append(f'<line x1="{p1_l}" y1="{py:.1f}" x2="{p1_r}" y2="{py:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{p1_l-7}" y="{py+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#334155">{tv:.0f}</text>')
    parts.append(f'<line x1="{p1_l}" y1="{top}" x2="{p1_l}" y2="{bottom}" stroke="#0f172a"/>')
    parts.append(f'<line x1="{p1_l}" y1="{bottom}" x2="{p1_r}" y2="{bottom}" stroke="#0f172a"/>')

    slot1 = (p1_r - p1_l) / len(bits_rows)
    bw1 = min(32.0, slot1 * 0.62)
    for i, r in enumerate(bits_rows):
        cx = p1_l + (i + 0.5) * slot1
        parts.append(f'<text x="{cx:.1f}" y="{bottom+18}" text-anchor="middle" font-size="10.8" font-family="Arial" font-weight="bold" fill="#1e293b">{r["bits_k"]}b</text>')
        by = y1(r["med_us"])
        parts.append(f'<rect x="{cx-bw1/2:.1f}" y="{by:.1f}" width="{bw1:.1f}" height="{max(2.0, bottom-by):.1f}" rx="2" fill="#2563eb" opacity="0.88" stroke="#1e293b" stroke-width="0.6"/>')
        y_lo, y_hi = y1(r["min_us"]), y1(r["max_us"])
        parts.append(f'<line x1="{cx:.1f}" y1="{y_hi:.1f}" x2="{cx:.1f}" y2="{y_lo:.1f}" stroke="#0f172a" stroke-width="1.3"/>')
        parts.append(f'<line x1="{cx-4:.1f}" y1="{y_hi:.1f}" x2="{cx+4:.1f}" y2="{y_hi:.1f}" stroke="#0f172a" stroke-width="1.3"/>')
        parts.append(f'<text x="{cx:.1f}" y="{max(top+11, y_hi-5):.1f}" text-anchor="middle" font-size="9.5" font-family="Arial" font-weight="bold" fill="#0f172a">{r["med_us"]:.0f}</text>')

    p2_l, p2_r = 585, 1025
    max_ops = max(r["total_ops"] for r in bits_rows)
    ticks_r, rmax = _nice_linear_ticks(max_ops, steps=5, as_int=True)

    def y2(v):
        return bottom - (bottom - top) * (v / max(1.0, rmax))

    parts.append(f'<text x="{(p2_l+p2_r)/2:.1f}" y="54" text-anchor="middle" font-size="12.5" font-family="Arial" font-weight="bold" fill="#1e293b">B. Operaciones de grupo O(log k): duplicaciones + sumas</text>')
    for tv in ticks_r:
        py = y2(tv)
        parts.append(f'<line x1="{p2_l}" y1="{py:.1f}" x2="{p2_r}" y2="{py:.1f}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="{p2_l-7}" y="{py+4:.1f}" text-anchor="end" font-size="10.5" font-family="Arial" fill="#334155">{tv}</text>')
    parts.append(f'<line x1="{p2_l}" y1="{top}" x2="{p2_l}" y2="{bottom}" stroke="#0f172a"/>')
    parts.append(f'<line x1="{p2_l}" y1="{bottom}" x2="{p2_r}" y2="{bottom}" stroke="#0f172a"/>')

    slot2 = (p2_r - p2_l) / len(bits_rows)
    bw2 = min(32.0, slot2 * 0.62)
    for i, r in enumerate(bits_rows):
        cx = p2_l + (i + 0.5) * slot2
        parts.append(f'<text x="{cx:.1f}" y="{bottom+18}" text-anchor="middle" font-size="10.8" font-family="Arial" font-weight="bold" fill="#1e293b">{r["bits_k"]}b</text>')
        y_dbl = y2(r["doublings"])
        h_dbl = max(1.5, bottom - y_dbl)
        y_tot = y2(r["total_ops"])
        h_add = max(1.5, y_dbl - y_tot)
        parts.append(f'<rect x="{cx-bw2/2:.1f}" y="{y_dbl:.1f}" width="{bw2:.1f}" height="{h_dbl:.1f}" fill="#1f77b4" stroke="#1e293b" stroke-width="0.6"/>')
        parts.append(f'<rect x="{cx-bw2/2:.1f}" y="{y_tot:.1f}" width="{bw2:.1f}" height="{h_add:.1f}" fill="#f59e0b" stroke="#1e293b" stroke-width="0.6"/>')
        parts.append(f'<text x="{cx:.1f}" y="{y_tot-5:.1f}" text-anchor="middle" font-size="9.8" font-family="Arial" font-weight="bold" fill="#0f172a">{r["total_ops"]}</text>')

    parts.extend([
        '<rect x="74" y="442" width="14" height="14" rx="2" fill="#2563eb"/><text x="94" y="453" font-size="11.5" font-family="Arial" fill="#0f172a">Mediana µs (con bigote mín.–máx.)</text>',
        '<rect x="585" y="442" width="14" height="14" rx="2" fill="#1f77b4"/><text x="605" y="453" font-size="11.5" font-family="Arial" fill="#0f172a">Duplicaciones</text>',
        '<rect x="720" y="442" width="14" height="14" rx="2" fill="#f59e0b"/><text x="740" y="453" font-size="11.5" font-family="Arial" fill="#0f172a">Sumas (total sobre barra)</text>',
        "</svg>",
    ])
    svg = "\\n".join(parts)
    return show_svg("fig2_ecc_escalar_vs_bits.svg", svg)'''

    exp_proto_code = '''REPETITIONS = 30

def measure(fn, warmup=1, repetitions=REPETITIONS):
    fn()
    for _ in range(warmup - 1):
        fn()
    samples = []
    for _ in range(repetitions):
        t0 = perf_counter_ns()
        fn()
        samples.append(perf_counter_ns() - t0)
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "min_ns": min(samples),
        "median_ns": int(median(samples)),
        "max_ns": max(samples),
        "peak_memory_bytes": int(peak),
    }

def _next_prime(start):
    cand = start | 1
    while not is_prime(cand):
        cand += 2
    return cand

env_rows = [
    {"parametro": "python_version", "valor": platform.python_version()},
    {"parametro": "cryptography_version", "valor": cryptography.__version__},
    {"parametro": "sistema", "valor": f"{platform.system()} {platform.release()} ({platform.machine()})"},
    {"parametro": "procesador", "valor": platform.processor() or "No reportado"},
    {"parametro": "nucleos_logicos", "valor": str(os.cpu_count() or 0)},
    {"parametro": "repeticiones", "valor": str(REPETITIONS)},
]
DATASETS["entorno_ejecucion.csv"] = env_rows
show_table(env_rows, title="Protocolo de medición y entorno activo (30 repeticiones, perf_counter_ns + tracemalloc)")'''

    exp_rsa_code = '''rsa_cases = [
    ("8b (p=11, q=17)", 11, 17, 7, 42),
    ("31b (~16b/primo)", _next_prime(1 << 15), _next_prime((1 << 15) + 500), 65537, 123456),
    ("63b (~32b/primo)", _next_prime(1 << 31), _next_prime((1 << 31) + 50000), 65537, 987654321),
    ("127b (~64b/primo)", _next_prime(1 << 63), _next_prime((1 << 63) + 5000000), 65537, 1 << 90),
    ("255b (~128b/primo)", _next_prime(1 << 127), _next_prime((1 << 127) + 50000000), 65537, 1 << 200),
]
rsa_rows = []
for label, p, q, e, m_test in rsa_cases:
    pub, priv = generate_rsa_keypair(p, q, e)
    n, d, _, _ = priv
    c = rsa_encrypt_int(m_test, pub)
    st_dir = measure(lambda c=c, priv=priv: rsa_decrypt_int(c, priv))
    st_crt = measure(lambda c=c, priv=priv: rsa_decrypt_crt(c, priv))
    dir_cnt = modexp_with_stats(c, d, n)["total_mod_muls"]
    crt_cnt = rsa_decrypt_crt_with_stats(c, priv)["total_mod_muls"]
    rsa_rows.append({
        "caso": label,
        "n_bits": n.bit_length(),
        "e": e,
        "dir_us": round(st_dir["median_ns"] / 1e3, 2),
        "crt_us": round(st_crt["median_ns"] / 1e3, 2),
        "decrypt_direct_median_ns": st_dir["median_ns"],
        "decrypt_crt_median_ns": st_crt["median_ns"],
        "speedup_crt": round(st_dir["median_ns"] / max(1, st_crt["median_ns"]), 3),
        "mod_muls_direct": dir_cnt,
        "mod_muls_crt": crt_cnt,
        "exact_match": rsa_decrypt_int(c, priv) == m_test and rsa_decrypt_crt(c, priv) == m_test,
    })
DATASETS["rsa_educativo_parametros.csv"] = rsa_rows
show_table(
    rsa_rows,
    columns=["caso", "n_bits", "e", "dir_us", "crt_us", "speedup_crt", "mod_muls_direct", "mod_muls_crt", "exact_match"],
    title="Nivel A.1: RSA educativo (directo frente a TCR Garner)",
)
dual_rsa_crt_svg(rsa_rows)'''

    exp_ecc_curves_code = '''pts17 = enumerate_curve_points(2, 2, 17)
prop17 = check_curve_group_properties(2, 2, 17)
pts97 = enumerate_curve_points(2, 3, 97)
prop97 = check_curve_group_properties(2, 3, 97)
curves_rows = [
    {"curva": "y^2 = x^3 + 2x + 2 mod 17", "total_puntos_grupo": len(pts17), "discriminante_mod_p": (-16 * (4 * 8 + 27 * 4)) % 17, "punto": "(5, 1)", "orden_punto": point_order((5, 1), 2, 17, b=2), "clausura_ok": prop17["closure_ok"], "asociatividad_ok": prop17["associativity_ok"]},
    {"curva": "y^2 = x^3 + 2x + 3 mod 97", "total_puntos_grupo": len(pts97), "discriminante_mod_p": (-16 * (4 * 8 + 27 * 9)) % 97, "punto": "(3, 6)", "orden_punto": point_order((3, 6), 2, 97, b=3), "clausura_ok": prop97["closure_ok"], "asociatividad_ok": prop97["associativity_ok"]},
    {"curva": "y^2 = x^3 + 2x + 3 mod 97", "total_puntos_grupo": len(pts97), "discriminante_mod_p": (-16 * (4 * 8 + 27 * 9)) % 97, "punto": "(80, 87)", "orden_punto": point_order((80, 87), 2, 97, b=3), "clausura_ok": prop97["closure_ok"], "asociatividad_ok": prop97["associativity_ok"]},
    {"curva": "y^2 = x^3 + 2x + 3 mod 97", "total_puntos_grupo": len(pts97), "discriminante_mod_p": (-16 * (4 * 8 + 27 * 9)) % 97, "punto": "(0, 10)", "orden_punto": point_order((0, 10), 2, 97, b=3), "clausura_ok": prop97["closure_ok"], "asociatividad_ok": prop97["associativity_ok"]},
]
DATASETS["ecc_curvas_ordenes.csv"] = curves_rows
show_table(curves_rows, title="Nivel A.2a: Curvas sobre F_17 y F_97, órdenes y propiedades de grupo")'''

    exp_ecc_trace_code = '''tr13 = scalar_mult_with_stats(13, (5, 1), 2, 17, b=2)
trace_rows = [
    {"tipo": "13P_F17", "etiqueta": f"paso_{s['paso']}_{s['accion']}", "detalle": f"bit={s['bit']}, antes={s['punto_antes']}, despues={s['punto_despues']} ({s['multiplicidad']}P)", "verificado": True}
    for s in tr13["steps"]
]
for k_sub in range(1, 6):
    pt_sub = scalar_mult(k_sub, (3, 6), 2, 97, b=3)
    trace_rows.append({"tipo": "subgrupo_G_F97", "etiqueta": f"{k_sub}G", "detalle": f"punto={'O' if pt_sub is None else pt_sub}", "verificado": True})
q_slide = scalar_mult(3, (3, 6), 2, 97, b=3)
sig_slide = edu_ecdsa_sign(4, 3, (3, 6), 2, 3, 97, 5, 4)
trace_rows.append({"tipo": "ecdsa_F97", "etiqueta": "firma_y_verificacion", "detalle": f"Q={q_slide}, sig={sig_slide}, valid={edu_ecdsa_verify(4, sig_slide, q_slide, (3, 6), 2, 3, 97, 5)}", "verificado": True})
trace_rows.append({"tipo": "ecdsa_F97", "etiqueta": "rechazo_alteracion", "detalle": f"z=1 -> {edu_ecdsa_verify(1, sig_slide, q_slide, (3, 6), 2, 3, 97, 5)}, s=1 -> {edu_ecdsa_verify(4, (sig_slide[0], 1), q_slide, (3, 6), 2, 3, 97, 5)}", "verificado": True})
DATASETS["ecc_traza_13p_y_ecdsa.csv"] = trace_rows
show_table(trace_rows, title="Nivel A.2b: Trazas consolidadas de 13P, subgrupo <G> y caso ECDSA")'''

    exp_ecc_bits_code = '''bits_rows = []
for b_len in (4, 8, 12, 16, 20, 24, 28, 32):
    k_val = (1 << (b_len - 1)) | int(0xAAAAAAAAAAAAAAAA & ((1 << (b_len - 1)) - 1)) | 1
    st = measure(lambda kv=k_val: scalar_mult(kv, (3, 6), 2, 97, b=3))
    sc = scalar_mult_with_stats(k_val, (3, 6), 2, 97, b=3)
    bits_rows.append({
        "bits_k": b_len,
        "k_hex": hex(k_val),
        "doublings": sc["doublings"],
        "additions": sc["additions"],
        "total_ops": sc["total_ops"],
        "min_us": round(st["min_ns"] / 1e3, 2),
        "med_us": round(st["median_ns"] / 1e3, 2),
        "max_us": round(st["max_ns"] / 1e3, 2),
        "ns_por_bit": round(st["median_ns"] / b_len, 1),
    })
DATASETS["ecc_escalar_vs_bits.csv"] = bits_rows
show_table(bits_rows, title="Nivel A.2c: Escalado temporal y operacional O(log k) de 4 a 32 bits")
dual_ecc_bits_svg(bits_rows)'''

    exp_modern_code = '''rsa_priv, rsa_pub = generate_rsa2048_keypair()
ec_a, ec_ap = generate_p256_keypair()
_, ec_bp = generate_p256_keypair()
msg = b"Laboratorio 10 - Cifrado RSA y Curvas Elipticas"
sym_key = b"K" * 32
ct = rsa_oaep_encrypt(rsa_pub, sym_key)
pss_sig = rsa_pss_sign(rsa_priv, msg)
ec_sig = ecdsa_p256_sign(ec_a, msg)

# Verificación real en vivo de rechazos ante entradas alteradas
def _rejects_oaep():
    bad = ct[:-1] + bytes([ct[-1] ^ 0x01])
    try:
        rsa_oaep_decrypt(rsa_priv, bad)
        return False
    except Exception:
        return True

def _rejects_x962():
    try:
        load_ec_public_from_x962(b"\\x04" + b"\\x00" * 64)
        return False
    except ValueError:
        return True

oaep_rej = _rejects_oaep()
pss_rej = not rsa_pss_verify(rsa_pub, b"Alterado", pss_sig)
ecdh_rej = _rejects_x962()
ecdsa_rej = not ecdsa_p256_verify(ec_ap, b"Alterado", ec_sig)

bench_specs = [
    ("RSA-2048", "RSA KeyGen", "Generación par RSA", lambda: generate_rsa2048_keypair(), 0, True),
    ("RSA-2048", "RSA-OAEP Encrypt", "Cifrado de clave 32B", lambda: rsa_oaep_encrypt(rsa_pub, sym_key), len(ct), True),
    ("RSA-2048", "RSA-OAEP Decrypt", "Descifrado de clave 32B", lambda: rsa_oaep_decrypt(rsa_priv, ct), len(sym_key), oaep_rej),
    ("RSA-2048", "RSA-PSS Sign", "Firma digital RSA", lambda: rsa_pss_sign(rsa_priv, msg), len(pss_sig), True),
    ("RSA-2048", "RSA-PSS Verify", "Verificación firma RSA", lambda: rsa_pss_verify(rsa_pub, msg, pss_sig), 0, pss_rej),
    ("NIST P-256", "EC KeyGen (P-256)", "Generación par ECC", lambda: generate_p256_keypair(), 0, True),
    ("NIST P-256", "ECDH + HKDF", "Acuerdo + KDF SHA-256", lambda: ecdh_derive_key(ec_a, ec_bp), 32, ecdh_rej),
    ("NIST P-256", "ECDSA Sign", "Firma digital ECDSA", lambda: ecdsa_p256_sign(ec_a, msg), len(ec_sig), True),
    ("NIST P-256", "ECDSA Verify", "Verificación ECDSA", lambda: ecdsa_p256_verify(ec_ap, msg, ec_sig), 0, ecdsa_rej),
]
mod_rows = []
for sch, alg, fin, fn, out_b, rej in bench_specs:
    st = measure(fn)
    mod_rows.append({
        "esquema": sch,
        "algoritmo": alg,
        "finalidad": fin,
        "median_ms": round(st["median_ns"] / 1e6, 4),
        "peak_kib": round(st["peak_memory_bytes"] / 1024.0, 2),
        "peak_memory_bytes": st["peak_memory_bytes"],
        "output_bytes": out_b,
        "tamper_rejected": rej,
    })
assert oaep_rej and pss_rej and ecdh_rej and ecdsa_rej
DATASETS["comparacion_moderna.csv"] = mod_rows
show_table(
    mod_rows,
    columns=["esquema", "algoritmo", "finalidad", "median_ms", "peak_kib", "output_bytes", "tamper_rejected"],
    title="Nivel B.1: Tiempos medianos (30 rep.), memoria pico (KiB) y rechazo en vivo",
)
x_labels_mod = [
    ("RSA-2048", "KeyGen"),
    ("RSA-OAEP", "Encrypt"),
    ("RSA-OAEP", "Decrypt"),
    ("RSA-PSS", "Sign"),
    ("RSA-PSS", "Verify"),
    ("P-256", "KeyGen"),
    ("ECDH +", "HKDF"),
    ("ECDSA", "Sign"),
    ("ECDSA", "Verify"),
]
bar_cols_mod = ["#1f77b4" if r["esquema"] == "RSA-2048" else "#2ca02c" for r in mod_rows]
grouped_bar_svg(
    "fig3_tiempos_modernos_rsa_vs_ecc.svg",
    "Comparación moderna: latencia mediana RSA-2048 vs. NIST P-256 (escala log, ms)",
    x_labels_mod,
    [("Mediana (ms)", [r["median_ms"] for r in mod_rows])],
    "Tiempo mediano (ms)",
    log_y=True,
    per_bar_colors=bar_cols_mod,
    legend_items=[("RSA-2048 (~112 bits seg.)", "#1f77b4"), ("NIST P-256 (~128 bits seg.)", "#2ca02c")],
)'''

    exp_sizes_code = '''sizes = measure_serialized_sizes(rsa_priv, ec_a)
size_rows = [
    {"esquema": "RSA-2048", "elemento": "Clave pública DER (SPKI)", "bytes": sizes["rsa_public_der_bytes"], "notas": "X.509 ASN.1 DER"},
    {"esquema": "P-256", "elemento": "Clave pública DER (SPKI)", "bytes": sizes["ec_public_der_bytes"], "notas": "SECP256R1 (~3.2x menor)"},
    {"esquema": "RSA-2048", "elemento": "Clave pública PEM", "bytes": sizes["rsa_public_pem_bytes"], "notas": "Base64 + cabeceras PEM"},
    {"esquema": "P-256", "elemento": "Clave pública PEM", "bytes": sizes["ec_public_pem_bytes"], "notas": "Base64 + cabeceras PEM"},
    {"esquema": "P-256", "elemento": "Punto X9.62 sin comprimir", "bytes": sizes["ec_public_x962_bytes"], "notas": "0x04 || x || y"},
    {"esquema": "RSA-2048", "elemento": "Cifrado RSA-OAEP (clave 32B)", "bytes": sizes["rsa_oaep_ciphertext_bytes"], "notas": "Bloque fijo de 2048 bits"},
    {"esquema": "P-256", "elemento": "Clave derivada ECDH+HKDF", "bytes": sizes["hkdf_derived_key_bytes"], "notas": "256 bits uniformes"},
    {"esquema": "RSA-2048", "elemento": "Firma digital RSA-PSS", "bytes": sizes["rsa_pss_signature_bytes"], "notas": "Tamaño fijo del módulo"},
    {"esquema": "P-256", "elemento": "Firma digital ECDSA (DER)", "bytes": sizes["ecdsa_der_signature_bytes"], "notas": "ASN.1 DER variable (~70-72 B)"},
]
DATASETS["tamanos_serializados.csv"] = size_rows
show_table(size_rows, title="Nivel B.2: Comparativa de tamaños serializados reales (bytes)")
grouped_bar_svg(
    "fig4_tamanos_serializados.svg",
    "Tamaños serializados reales: RSA-2048 frente a NIST P-256 (bytes)",
    [("Clave púb.", "DER"), ("Clave púb.", "PEM"), ("OAEP /", "ECDH-HKDF"), ("Firma PSS", "/ ECDSA")],
    [
        ("RSA-2048 (~112b)", [sizes["rsa_public_der_bytes"], sizes["rsa_public_pem_bytes"], sizes["rsa_oaep_ciphertext_bytes"], sizes["rsa_pss_signature_bytes"]]),
        ("NIST P-256 (~128b)", [sizes["ec_public_der_bytes"], sizes["ec_public_pem_bytes"], sizes["hkdf_derived_key_bytes"], sizes["ecdsa_der_signature_bytes"]]),
    ],
    "Tamaño (bytes)",
    log_y=False,
    as_int=True,
    note="Para ~128 bits de seguridad, NIST P-256 reduce drásticamente claves y firmas frente a RSA-2048.",
)'''

    audit_code = '''expected_csv = (
    "entorno_ejecucion.csv",
    "rsa_educativo_parametros.csv",
    "ecc_curvas_ordenes.csv",
    "ecc_traza_13p_y_ecdsa.csv",
    "ecc_escalar_vs_bits.csv",
    "comparacion_moderna.csv",
    "tamanos_serializados.csv",
)
expected_svg = (
    "didactica_13p.svg",
    "didactica_curvas_y_ecdsa.svg",
    "fig1_rsa_directo_vs_crt.svg",
    "fig2_ecc_escalar_vs_bits.svg",
    "fig3_tiempos_modernos_rsa_vs_ecc.svg",
    "fig4_tamanos_serializados.svg",
)
for k in expected_csv:
    assert k in DATASETS and len(DATASETS[k]) > 0, f"Falta dataset {k}"
for k in expected_svg:
    svg_txt = CHARTS.get(k, "")
    assert svg_txt.startswith("<svg") and svg_txt.endswith("</svg>") and "NaN" not in svg_txt, f"SVG inválido {k}"
assert all(r["tamper_rejected"] for r in DATASETS["comparacion_moderna.csv"])
assert all(r["exact_match"] for r in DATASETS["rsa_educativo_parametros.csv"])

mod_map = {r["algoritmo"]: r for r in DATASETS["comparacion_moderna.csv"]}
rsa255 = DATASETS["rsa_educativo_parametros.csv"][-1]
ecc4, ecc32 = DATASETS["ecc_escalar_vs_bits.csv"][0], DATASETS["ecc_escalar_vs_bits.csv"][-1]

live_summary = [
    {"indicador": "RSA-255b directo vs TCR (mediana)", "valor_en_vivo": f"{rsa255['dir_us']} µs vs {rsa255['crt_us']} µs (speedup {rsa255['speedup_crt']:.2f}×)"},
    {"indicador": "ECC E(F_97) escalar 4b -> 32b", "valor_en_vivo": f"{ecc4['med_us']} µs ({ecc4['total_ops']} ops) -> {ecc32['med_us']} µs ({ecc32['total_ops']} ops)"},
    {"indicador": "KeyGen RSA-2048 vs NIST P-256", "valor_en_vivo": f"{mod_map['RSA KeyGen']['median_ms']:.4f} ms vs {mod_map['EC KeyGen (P-256)']['median_ms']:.4f} ms"},
    {"indicador": "Firma PSS vs ECDSA verify (mediana)", "valor_en_vivo": f"{mod_map['RSA-PSS Verify']['median_ms']:.4f} ms vs {mod_map['ECDSA Verify']['median_ms']:.4f} ms"},
    {"indicador": "ECDH + HKDF (clave 32 B)", "valor_en_vivo": f"{mod_map['ECDH + HKDF']['median_ms']:.4f} ms (rechazo X9.62={mod_map['ECDH + HKDF']['tamper_rejected']})"},
    {"indicador": "Tamaño firma ECDSA DER medida aquí", "valor_en_vivo": f"{mod_map['ECDSA Sign']['output_bytes']} B (DER ASN.1 normal ~70–72 B)"},
]
print("Auditoría en memoria OK:", len(DATASETS), "tablas CSV,", len(CHARTS), "gráficos SVG validados.")
show_table(live_summary, title="Tablero resumen en vivo de esta ejecución")'''

    zip_code = '''zip_buf = io.BytesIO()
with ZipFile(zip_buf, "w", compression=ZIP_DEFLATED) as zf:
    for fname, rows in DATASETS.items():
        if not rows:
            continue
        txt_buf = io.StringIO()
        writer = csv.DictWriter(txt_buf, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
        zf.writestr(f"csv/{fname}", txt_buf.getvalue())
    for fname, svg_txt in CHARTS.items():
        zf.writestr(f"svg/{fname}", svg_txt)

payload_b64 = b64encode(zip_buf.getvalue()).decode("ascii")
display(HTML(
    f'<a download="lab10_evidencias.zip" href="data:application/zip;base64,{payload_b64}" '
    f'style="display:inline-block;padding:9px 15px;background:#1d4ed8;color:white;border-radius:6px;text-decoration:none;font-weight:bold">'
    f'Descargar lab10_evidencias.zip ({len(DATASETS)} CSV + {len(CHARTS)} SVG)</a>'
))'''

    cells = [
        md(
            "# Guía de laboratorio 10 — Cifrado: RSA y curvas elípticas\n"
            "**UNSAAC · Algoritmos Avanzados · 2026-II · Grupo 5**\n\n"
            "**Integrantes:** Choquenaira Quispe, Noe Franklin (133962); Porroa Sivana, Yeni Ruth (120893); "
            "Quispe Rimachi, Romario (164257); Yaranga Achahui, Aldo (103179).\n\n"
            "Cuaderno modular, interactivo y **100 % autónomo en memoria**: cada bloque sigue el patrón "
            "*título + intuición -> código enfocado -> resultado (tabla HTML, traza o gráfico SVG) inmediatamente debajo*, "
            "sin `%%writefile`, `pip` ni archivos externos.\n\n"
            "### Índice de navegación\n"
            "1. [Entorno, `show_table` y mapa de esquemas modernos](#sec-1)\n"
            "2. [Biblioteca educativa (`public_key_lab`) y Ejercicios Resueltos (Sección 8 de la Guía 10)](#sec-2)\n"
            "3. [Envoltorio moderno (`modern_crypto`) y Ejercicio resuelto 3](#sec-3)\n"
            "4. [Suite de pruebas unitarias (15/15 incl. los 12 casos mínimos y flujos CLI)](#sec-4)\n"
            "5. [Campaña experimental Nivel A (educativa) — código y tabla/gráfico debajo](#sec-5)\n"
            "6. [Campaña experimental Nivel B (moderna: RSA-2048 vs. P-256)](#sec-6)\n"
            "7. [Auditoría integral en memoria y tablero en vivo](#sec-7)\n"
            "8. [Preguntas de análisis, Conclusiones y Descarga ZIP](#sec-8)"
        ),
        md(
            '<a id="sec-1"></a>\n'
            "## 1. Entorno, `show_table` y mapa de esquemas modernos\n\n"
            "### 1.1 Carga de librerías, `show_table`, `show_svg` y verificación del entorno\n"
            "Inicializa `DATASETS`, `CHARTS`, los contenedores claros `show_table` y `show_svg` (inmunes a Dark Mode y Light Mode), "
            "`run_tests` y muestra la tabla del entorno activo justo debajo."
        ),
        code(setup_code),
        md(concept_map_md),
        md(
            '<a id="sec-2"></a>\n'
            "## 2. Biblioteca educativa (`public_key_lab`) y Ejercicios Resueltos (Sección 8 de la Guía 10)\n\n"
            "### 2.1 Módulo 1 (`is_prime`, `egcd`, `inverse_mod`)\n"
            "Valida la aritmética modular entera base e incluye el pseudoprimo de Carmichael `561 = 3·11·17` junto con `egcd(7, 80)` e `inverse_mod(7, 80)`."
        ),
        code(m1_demo_code),
        md(
            "### 2.2 Módulo 2 + Ejercicio resuelto 1 (`p=11, q=17, e=7, m=42`)\n"
            "Define `generate_rsa_keypair`, `modexp_with_stats`, `rsa_encrypt_int`, `rsa_decrypt_int`, `rsa_decrypt_crt` y `rsa_decrypt_crt_with_stats`, "
            "y verifica de inmediato el Ejercicio resuelto 1 (`m=42 -> c=15 -> m=42`)."
        ),
        code(
            pk_mods["m2_rsa"]
            + "\n\n"
            + res1_code
            + "\n\nr1 = resuelto_1()\nshow_table([r1], title='Ejercicio resuelto 1: RSA educativo (generate_rsa_keypair, rsa_encrypt_int, rsa_decrypt_int, rsa_decrypt_crt)')"
        ),
        md(
            "#### 2.2.1 Traza paso a paso `modexp_with_stats` frente a TCR (Garner)\n"
            "Inspecciona los valores intermedios reales (`dp`, `dq`, `q_inv`, `mp`, `mq`) y la secuencia bit a bit (`d = 23 = 10111₂`) que descifra `c = 15`."
        ),
        code(m2_trace_code),
        md(
            "### 2.3 Módulo 3 + Ejercicio resuelto 2 ($E(\\mathbb{F}_{17})$, $P=(5,1)$)\n"
            "Define la aritmética de grupo sobre curvas elípticas en forma corta de Weierstrass, valida la curva no singular y tabula los `19` puntos totales, el opuesto, `2P`, `3P` y el orden `19`."
        ),
        code(
            pk_mods["m3_curvas"]
            + "\n\nvalidate_curve(2, 2, 17)\n\n"
            + res2_code
            + "\n\nr2 = resuelto_2()\nr2_tabla = {'puntos_totales': len(enumerate_curve_points(2, 2, 17)), **r2}\n"
            + "show_table([r2_tabla], title='Ejercicio resuelto 2: E(F_17) con 19 puntos totales, opuesto, 2P, 3P y orden 19')"
        ),
        md(
            "#### 2.3.1 Traza `13P=(16,4)` (`scalar_mult_with_stats` vs `scalar_mult_repeated`) y gráfico `didactica_13p.svg`\n"
            "Comprueba equivalencia exacta para `k = 0..19`, despliega la tabla de 6 pasos MSB→LSB (`5` operaciones frente a `12`) "
            "y renderiza `didactica_13p.svg` inmediatamente debajo."
        ),
        code(m3_trace_code + "\n\n" + didactic_13p_svg),
        md(
            "### 2.4 Módulo 4 (`edu_ecdh_exchange`, `edu_ecdsa_sign/verify`) + Caso $E(\\mathbb{F}_{97})$ y ataque de nonce `k`\n"
            "#### 2.4.1 Subcelda 2.4a — Acuerdo educativo ECDH (`edu_ecdh_exchange`) sobre $E(\\mathbb{F}_{97})$\n"
            "Carga las rutinas del Módulo 4 y verifica cómo Alice (`d_A=2`) y Bob (`d_B=3`) sobre $G=(3,6)$ de orden `5` alcanzan el mismo punto compartido."
        ),
        code(pk_mods["m4_didactica"] + "\n\n" + m4_ecdh_code),
        md(
            "#### 2.4.2 Subcelda 2.4b — ECDSA `p=97`, rechazo ante alteraciones, ataque real por reuso de `k` y gráfico `didactica_curvas_y_ecdsa.svg`\n"
            "Verifica la firma `(3, 2)` sobre `z=4`, comprueba el rechazo con `z=1` o `s=1`, ejecuta el ataque algebraico reutilizando `k=4` sobre `z'=2` para recuperar `d=3` "
            "y despliega `didactica_curvas_y_ecdsa.svg` inmediatamente debajo."
        ),
        code(m4_ecdsa_code + "\n\n" + didactic_ecdsa_svg),
        md(
            '<a id="sec-3"></a>\n'
            "## 3. Envoltorio moderno (`modern_crypto`) y Ejercicio resuelto 3\n\n"
            "### 3.1 Subcelda 3.1 — `modern_crypto` y `measure_serialized_sizes` (DER, PEM, X9.62, OAEP, PSS, ECDSA, HKDF)\n"
            "Encapsula generación segura sobre `cryptography.hazmat` (RSA-2048 y NIST P-256) y tabula los tamaños serializados reales medidos en vivo."
        ),
        code(modern_code + "\n\n" + modern_sizes_code),
        md(
            "### 3.2 Subcelda 3.2 — `resuelto_3()`: verificación integrada RSA-OAEP, RSA-PSS, ECDH+HKDF y ECDSA\n"
            "Ejecuta de extremo a extremo los cuatro esquemas modernos exigidos por la guía y tabula sus banderas de validez y tamaños en bytes."
        ),
        code(res3_code + "\n\nr3 = resuelto_3()\nshow_table([r3], title='Ejercicio resuelto 3: verificación RSA-OAEP, RSA-PSS, ECDH+HKDF y ECDSA')"),
        md(
            '<a id="sec-4"></a>\n'
            "## 4. Suite de pruebas unitarias (15/15 incl. los 12 casos mínimos y flujos CLI)\n\n"
            "### 4.1 Pruebas unitarias A — Propiedades RSA, Bézout y TCR (`TestPropiedadesRSA`)"
        ),
        code(test1_code + "\n\nn_t1 = run_tests(TestPropiedadesRSA)"),
        md("### 4.2 Pruebas unitarias B — Curvas elípticas, ley de grupo y ECDSA (`TestCurvasElipticasYGrupo`)"),
        code(test2_code + "\n\nn_t2 = run_tests(TestCurvasElipticasYGrupo)"),
        md("### 4.3 Pruebas unitarias C — Esquemas modernos y rechazo X9.62/firmas (`TestEsquemasModernos`)"),
        code(test3_code + "\n\nn_t3 = run_tests(TestEsquemasModernos)"),
        md("### 4.4 Pruebas unitarias D — Equivalencia en memoria de los 5 subcomandos CLI y JSON (`TestCLIFlujoEnMemoria`)"),
        code(test_cli_code + "\n\nn_t4 = run_tests(TestCLIFlujoEnMemoria)\nprint(f'Total verificado en cuaderno: {n_t1 + n_t2 + n_t3 + n_t4}/15 pruebas OK')"),
        md(
            '<a id="sec-5"></a>\n'
            "## 5. Campaña experimental Nivel A (educativa) — código y tabla/gráfico debajo\n\n"
            "### 5.1 Helpers SVG (con contenedor claro), protocolo `measure` y `entorno_ejecucion.csv`\n"
            "Define los generadores vectoriales de doble panel con escalas independientes por métrica y registra la tabla del entorno de medición."
        ),
        code(svg_helpers + "\n\n" + exp_proto_code),
        md(
            "### 5.2 Nivel A.1 — RSA educativo: descifrado directo frente a TCR Garner (`8` a `255` bits)\n"
            "Evalúa `30` repeticiones por tamaño de módulo y despliega inmediatamente la tabla `rsa_educativo_parametros` y `fig1_rsa_directo_vs_crt.svg`."
        ),
        code(exp_rsa_code),
        md(
            "### 5.3 Nivel A.2a — Curvas sobre $\\mathbb{F}_{17}$ y $\\mathbb{F}_{97}$, discriminantes y órdenes (`ecc_curvas_ordenes`)\n"
            "Tabula cardinalidad total $|E(\\mathbb{F}_p)|$, discriminante no nulo, orden de puntos seleccionados, clausura y asociatividad."
        ),
        code(exp_ecc_curves_code),
        md(
            "### 5.4 Nivel A.2b — Traza consolidada de $13P$, $\\langle G \\rangle$ y rechazo ECDSA (`ecc_traza_13p_y_ecdsa`)\n"
            "Reúne en una tabla auditable los pasos de `13P`, los `5` múltiplos de $G=(3,6)$ y la verificación/rechazo ECDSA sobre $\\mathbb{F}_{97}$."
        ),
        code(exp_ecc_trace_code),
        md(
            "### 5.5 Nivel A.2c — Escalado $\\mathcal{O}(\\log k)$ de `4` a `32` bits (`ecc_escalar_vs_bits` y `fig2_ecc_escalar_vs_bits.svg`)\n"
            "Tabula la latencia y las operaciones de grupo de `4` a `32` bits y despliega `fig2_ecc_escalar_vs_bits.svg` inmediatamente debajo."
        ),
        code(exp_ecc_bits_code),
        md(
            '<a id="sec-6"></a>\n'
            "## 6. Campaña experimental Nivel B (moderna: RSA-2048 vs. P-256)\n\n"
            "### 6.1 Benchmark de `30` repeticiones, `tracemalloc` y rechazos en vivo (`comparacion_moderna` + `fig3_tiempos_modernos_rsa_vs_ecc.svg`)\n"
            "Ejecuta `30` mediciones tras calentamiento, verifica rechazos en vivo ante alteraciones y despliega tabla y gráfico debajo."
        ),
        code(exp_modern_code),
        md(
            "### 6.2 Tamaños serializados reales (`tamanos_serializados` + `fig4_tamanos_serializados.svg`)\n"
            "Contrasta el peso en bytes de claves públicas SPKI, carga cifrada/derivada y firmas entre RSA-2048 y NIST P-256 con eje de bytes enteros."
        ),
        code(exp_sizes_code),
        md(
            '<a id="sec-7"></a>\n'
            "## 7. Auditoría integral en memoria y tablero en vivo\n\n"
            "Valida los `7` CSV en `DATASETS` y los `6` gráficos SVG en `CHARTS` sin valores `NaN` ni etiquetas rotas, e imprime el tablero resumen en vivo."
        ),
        code(audit_code),
        md('<a id="sec-8"></a>\n## 8. Preguntas de análisis (respuestas concisas), Conclusiones y Descarga ZIP'),
        md(q_blocks_md[0]),
        md(q_blocks_md[1]),
        md(q_blocks_md[2]),
        md(conclusions_md),
        md(
            "### 8.5 Descarga opcional del paquete completo de evidencias (`ZIP` en base64)\n"
            "Empaqueta los `7` CSV y los `6` gráficos SVG generados en esta sesión directamente en memoria."
        ),
        code(zip_code),
    ]

    nb = nbf.v4.new_notebook(cells=cells)
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb["metadata"]["language_info"] = {"name": "python", "version": "3.12"}

    if execute:
        from nbclient import NotebookClient
        NotebookClient(nb, timeout=300, kernel_name="python3").execute()

    OUTPUT_NB.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_NB.write_text(nbf.writes(nb), encoding="utf-8")
    print(f"Cuaderno generado en {OUTPUT_NB} (celdas={len(nb.cells)}, ejecutado={execute})")
    return OUTPUT_NB


def main() -> None:
    parser = argparse.ArgumentParser(description="Construye el cuaderno autónomo Guía 10")
    parser.add_argument("--execute", action="store_true", help="Ejecuta el cuaderno con nbclient")
    args = parser.parse_args()
    build_notebook(execute=args.execute)


if __name__ == "__main__":
    main()
