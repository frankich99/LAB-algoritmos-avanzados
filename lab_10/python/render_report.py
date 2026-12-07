"""Generador unificado de código, salidas y tablas LaTeX desde los CSV verificados (Guía 10)."""

from __future__ import annotations

import csv
from inspect import getsource
from pathlib import Path
from pprint import pformat
import re

from ejercicios_resueltos import resuelto_1, resuelto_2, resuelto_3

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
SECTIONS_DIR = BASE_DIR.parent / "latex" / "secciones"


def _rows(name: str) -> list[dict]:
    with (RESULTS_DIR / name).open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _tex_esc(text: str) -> str:
    return (
        text.replace("\\", r"\textbackslash{}")
        .replace("_", r"\_")
        .replace("%", r"\%")
        .replace("&", r"\&")
        .replace("^", r"\textasciicircum{}")
        .replace("<", r"\textless{}")
        .replace(">", r"\textgreater{}")
        .replace("~", r"$\approx$")
    )


def render_resueltos() -> None:
    """Inserta código fuente real y salida ejecutada de los 3 ejercicios resueltos."""
    specs = (
        (1, resuelto_1, "RSA educativo (p=11, q=17, e=7) y descifrado mediante TCR"),
        (2, resuelto_2, r"Grupo de puntos sobre $E(\mathbb{F}_{17})$ y multiplicación escalar"),
        (3, resuelto_3, "RSA-OAEP, RSA-PSS, ECDH+HKDF y ECDSA con cryptography"),
    )
    for num, fn, title in specs:
        code = getsource(fn).rstrip()
        out = pformat(fn(), width=76, sort_dicts=False)
        content = (
            f"\\begin{{lstlisting}}[language=Python,caption={{{title}: código ejecutable}}]\n"
            f"{code}\n"
            "\\end{lstlisting}\n"
            "\\noindent\\textbf{Resultado de la ejecución:}\n"
            "\\begin{lstlisting}[style=consolestyle]\n"
            f">>> {fn.__name__}()\n{out}\n"
            "\\end{lstlisting}\n"
        )
        (SECTIONS_DIR / f"02_resuelto_{num}_generado.tex").write_text(content, encoding="utf-8")


def render_rsa_educational_table() -> None:
    rows = _rows("rsa_educativo_parametros.csv")
    lines = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Parámetros de RSA educativo, tiempos medianos (30 rep.) y comparación directo frente a TCR}\label{tab:rsa_educativo}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}lrrrrrrrr@{}}\toprule",
        r"Caso & $n$ (bits) & $e$ & Directo med. ($\mu$s) & TCR med. ($\mu$s) & Aceler. & Muls. dir. & Muls. TCR & Exacto \\ \midrule",
    ]
    for r in rows:
        dir_us = int(r["decrypt_direct_median_ns"]) / 1e3
        crt_us = int(r["decrypt_crt_median_ns"]) / 1e3
        ok_lbl = "Sí" if r["exact_match"] == "True" else "No"
        lines.append(
            f"{_tex_esc(r['caso'])} & {r['n_bits']} & {r['e']} & "
            f"{dir_us:.2f} & {crt_us:.2f} & {float(r['speedup_crt']):.2f}$\\times$ & "
            f"{r['mod_muls_direct']} & {r['mod_muls_crt']} & {ok_lbl} \\\\"
        )
    lines.extend([r"\bottomrule\end{tabular}}%", r"\end{table}"])
    (SECTIONS_DIR / "04_tab_rsa_educativo.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_ecc_tables() -> None:
    curvas = _rows("ecc_curvas_ordenes.csv")
    lines_c = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Curvas educativas sobre $\mathbb{F}_{17}$ y $\mathbb{F}_{97}$, puntos totales, órdenes y propiedades de grupo}\label{tab:ecc_curvas}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}lrrrrlcc@{}}\toprule",
        r"Curva & $|E(\mathbb{F}_p)|$ & $\Delta \bmod p$ & Punto & Orden & Clausura & Asoc. \\ \midrule",
    ]
    for r in curvas:
        cl_lbl = "Sí" if r["clausura_ok"] == "True" else "No"
        as_lbl = "Sí" if r["asociatividad_ok"] == "True" else "No"
        lines_c.append(
            f"\\texttt{{{_tex_esc(r['curva'])}}} & {r['total_puntos_grupo']} & "
            f"{r['discriminante_mod_p']} & \\texttt{{{_tex_esc(r['punto'])}}} & "
            f"{r['orden_punto']} & {cl_lbl} & {as_lbl} \\\\"
        )
    lines_c.extend([r"\bottomrule\end{tabular}}%", r"\end{table}"])
    (SECTIONS_DIR / "04_tab_ecc_curvas.tex").write_text("\n".join(lines_c) + "\n", encoding="utf-8")

    traza = _rows("ecc_traza_13p_y_ecdsa.csv")
    lines_t = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Traza ejecutada de $13P$, subgrupo $\langle G \rangle$ en $\mathbb{F}_{97}$ y verificación ECDSA ($p=97, d=3, z=4, k=4$)}\label{tab:traza_ecdsa}",
        r"\begin{tabularx}{\textwidth}{@{}ll>{\raggedright\arraybackslash}Xc@{}}\toprule",
        r"Bloque & Paso / Caso & Detalle verificado & Estado \\ \midrule",
    ]
    for r in traza:
        ok_lbl = "OK" if r["verificado"] == "True" else "Fallo"
        lines_t.append(
            f"{_tex_esc(r['tipo'])} & {_tex_esc(r['etiqueta'])} & "
            f"\\texttt{{{_tex_esc(r['detalle'])}}} & {ok_lbl} \\\\"
        )
    lines_t.extend([r"\bottomrule\end{tabularx}\end{table}"])
    (SECTIONS_DIR / "04_tab_traza_ecdsa.tex").write_text("\n".join(lines_t) + "\n", encoding="utf-8")

    bits_rows = _rows("ecc_escalar_vs_bits.csv")
    lines_b = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Multiplicación escalar educativa frente a la longitud binaria de $k$ sobre $E(\mathbb{F}_{97})$ (30 rep.)}\label{tab:ecc_bits}",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}rlrrrrrrr@{}}\toprule",
        r"Bits ($k$) & $k$ (hex) & Dupl. & Sumas & Ops. tot. & Mín. ($\mu$s) & Med. ($\mu$s) & Máx. ($\mu$s) & ns/bit \\ \midrule",
    ]
    for r in bits_rows:
        lines_b.append(
            f"{r['bits_k']} & \\texttt{{{_tex_esc(r['k_hex'])}}} & {r['doublings']} & "
            f"{r['additions']} & {r['total_ops']} & "
            f"{int(r['min_ns']) / 1e3:.2f} & {int(r['median_ns']) / 1e3:.2f} & "
            f"{int(r['max_ns']) / 1e3:.2f} & {float(r['ns_por_bit']):.1f} \\\\"
        )
    lines_b.extend([r"\bottomrule\end{tabular}\end{table}"])
    (SECTIONS_DIR / "04_tab_ecc_bits.tex").write_text("\n".join(lines_b) + "\n", encoding="utf-8")


def render_modern_tables() -> None:
    mod = _rows("comparacion_moderna.csv")
    lines_m = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Tiempos en núcleo (mín./med./máx., 30 rep.) y memoria pico (\texttt{tracemalloc}) para RSA-2048 y P-256}\label{tab:comparacion_moderna}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}lllrrrrrc@{}}\toprule",
        r"Esquema & Operación & Finalidad & Mín. (ms) & Med. (ms) & Máx. (ms) & Pico RAM (KiB) & Rechazo alt. \\ \midrule",
    ]
    for r in mod:
        rej = "Sí" if r["tamper_rejected"] == "True" else "No"
        lines_m.append(
            f"{_tex_esc(r['esquema'])} & {_tex_esc(r['algoritmo'])} & {_tex_esc(r['finalidad'])} & "
            f"{int(r['min_ns']) / 1e6:.3f} & {float(r['median_ms']):.3f} & "
            f"{int(r['max_ns']) / 1e6:.3f} & {int(r['peak_memory_bytes']) / 1024.0:.1f} & {rej} \\\\"
        )
    lines_m.extend([r"\bottomrule\end{tabular}}%", r"\end{table}"])
    (SECTIONS_DIR / "04_tab_comparacion_moderna.tex").write_text("\n".join(lines_m) + "\n", encoding="utf-8")

    tam = _rows("tamanos_serializados.csv")
    lines_s = [
        r"\begin{table}[H]\centering\footnotesize",
        r"\caption{Tamaños serializados reales de claves, cifrado OAEP, secreto ECDH y firmas (bytes)}\label{tab:tamanos_serializados}",
        r"\begin{tabularx}{\textwidth}{@{}llr>{\raggedright\arraybackslash}X@{}}\toprule",
        r"Esquema & Elemento serializado & Tamaño (B) & Observación \\ \midrule",
    ]
    for r in tam:
        lines_s.append(
            f"{_tex_esc(r['esquema'])} & {_tex_esc(r['elemento'])} & "
            f"{r['bytes']} & {_tex_esc(r['notas'])} \\\\"
        )
    lines_s.extend([r"\bottomrule\end{tabularx}\end{table}"])
    (SECTIONS_DIR / "04_tab_tamanos_serializados.tex").write_text("\n".join(lines_s) + "\n", encoding="utf-8")


def render_dynamic_summary() -> None:
    rsa_edu = _rows("rsa_educativo_parametros.csv")
    bits_rows = _rows("ecc_escalar_vs_bits.csv")
    mod = {r["algoritmo"]: r for r in _rows("comparacion_moderna.csv")}
    tam = {(r["esquema"], r["elemento"]): r for r in _rows("tamanos_serializados.csv")}

    last_rsa = rsa_edu[-1]
    b4, b32 = bits_rows[0], bits_rows[-1]
    rsa_kg = mod["RSA KeyGen"]
    ec_kg = mod["EC KeyGen (P-256)"]
    oaep_enc = mod["RSA-OAEP Encrypt"]
    oaep_dec = mod["RSA-OAEP Decrypt"]
    pss_sign = mod["RSA-PSS Sign"]
    pss_ver = mod["RSA-PSS Verify"]
    ecdh = mod["ECDH + HKDF"]
    ecdsa_sign = mod["ECDSA Sign"]
    ecdsa_ver = mod["ECDSA Verify"]

    rsa_der = tam[("RSA-2048", "Clave pública DER (SPKI)")]["bytes"]
    ec_der = tam[("P-256", "Clave pública DER (SPKI)")]["bytes"]
    pss_b = tam[("RSA-2048", "Firma digital RSA-PSS")]["bytes"]
    ecdsa_b = tam[("P-256", "Firma digital ECDSA (DER)")]["bytes"]

    text = (
        "\\noindent\\textbf{Lectura cuantitativa de los resultados.} "
        f"En la etapa educativa de RSA, al escalar el módulo hasta ${last_rsa['n_bits']}$~bits, el TCR repartió "
        f"el descifrado en dos subproblemas de mitad de tamaño (${last_rsa['mod_muls_crt']}$ productos de $\\approx 128$~bits "
        f"frente a ${last_rsa['mod_muls_direct']}$ de ${last_rsa['n_bits']}$~bits), "
        f"reduciendo el costo por multiplicación hasta lograr una aceleración mediana de ${float(last_rsa['speedup_crt']):.2f}\\times$. "
        f"En ECC educativa sobre $E(\\mathbb{{F}}_{{97}})$, al ampliar el escalar $k$ de ${b4['bits_k']}$~bits "
        f"(${b4['total_ops']}$ ops., ${int(b4['median_ns'])/1e3:.2f}$~$\\mu$s) a ${b32['bits_k']}$~bits "
        f"(${b32['total_ops']}$ ops., ${int(b32['median_ns'])/1e3:.2f}$~$\\mu$s), el costo creció de forma lineal con $\\log_2 k$. "
        f"Ya en el nivel moderno con \\texttt{{cryptography}} ($30$ repeticiones), generar un par P-256 tomó apenas "
        f"${float(ec_kg['median_ms']):.3f}$~ms frente a ${float(rsa_kg['median_ms']):.3f}$~ms en RSA-2048. "
        f"Al comparar primitivas por finalidad, RSA-OAEP cifró y descifró una clave de $32$~B en "
        f"${float(oaep_enc['median_ms']):.3f}$~ms y ${float(oaep_dec['median_ms']):.3f}$~ms respectivamente, "
        f"mientras que ECDH+HKDF acordó una clave equivalente en ${float(ecdh['median_ms']):.3f}$~ms. "
        f"En firma digital, RSA-PSS firmó en ${float(pss_sign['median_ms']):.3f}$~ms y verificó en "
        f"${float(pss_ver['median_ms']):.3f}$~ms (firma de ${pss_b}$~B), invirtiendo la asimetría respecto a ECDSA P-256, "
        f"que firmó en ${float(ecdsa_sign['median_ms']):.3f}$~ms y verificó en ${float(ecdsa_ver['median_ms']):.3f}$~ms "
        f"(firma DER de ${ecdsa_b}$~B); además, la clave pública DER de P-256 (${ec_der}$~B) resultó claramente más compacta que la de RSA-2048 (${rsa_der}$~B).\\par\n"
    )
    (SECTIONS_DIR / "04_analisis_dinamico.tex").write_text(text, encoding="utf-8")


def check_conclusions_word_count() -> None:
    conc = SECTIONS_DIR / "06_conclusiones.tex"
    if not conc.exists():
        return
    raw = conc.read_text(encoding="utf-8")
    clean = re.sub(r"(?<!\\)%.*", "", raw)
    clean = re.sub(r"\\section\{[^}]*\}", "", clean)
    clean = re.sub(r"\\textbf\{([^}]*)\}", r"\1", clean)
    clean = re.sub(r"\\emph\{([^}]*)\}", r"\1", clean)
    clean = re.sub(r"\\texttt\{([^}]*)\}", r"\1", clean)
    clean = re.sub(r"\$[^$]*\$", " expr ", clean)
    clean = re.sub(r"\\[a-zA-Z]+(\[[^\]]*\])?", " ", clean)
    clean = clean.replace(r"\_", "_").replace(r"\,", "").replace(r"\%", " % ")
    words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\-]+", clean)
    count = len(words)
    print(f"Conteo de palabras en 06_conclusiones.tex: {count} (rango guía: 250-350)")
    assert 250 <= count <= 350, f"Conclusiones fuera de rango (250-350): {count} palabras"


def render_all() -> None:
    SECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    render_resueltos()
    render_rsa_educational_table()
    render_ecc_tables()
    render_modern_tables()
    render_dynamic_summary()
    check_conclusions_word_count()
    print("Secciones y tablas LaTeX generadas correctamente desde los CSV auditados.")


if __name__ == "__main__":
    render_all()
