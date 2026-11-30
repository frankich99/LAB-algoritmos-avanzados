"""Generador unificado de código, salidas y tablas LaTeX desde los CSV verificados (Guía 09)."""

from __future__ import annotations

import csv
from inspect import getsource
from pathlib import Path
from pprint import pformat
import re

from ejercicios_resueltos import resuelto_1, resuelto_2, resuelto_3
from case_generator import build_benchmark_corpus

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
    )


def render_resueltos() -> None:
    """Inserta código fuente real y salida ejecutada de los 3 ejercicios resueltos."""
    specs = (
        (1, resuelto_1, "Huffman completo sobre bytes"),
        (2, resuelto_2, "Reconstrucción Huffman canónica y metadatos"),
        (3, resuelto_3, "RLE binario y tamaño total"),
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


def render_corpus_table() -> None:
    corpus = build_benchmark_corpus()
    lines = [
        r"\begin{table}[H]\centering\footnotesize",
        r"\caption{Conjunto mínimo de datos utilizado, tamaño original y procedencia}\label{tab:corpus}",
        r"\begin{tabularx}{\textwidth}{@{}llrl>{\raggedright\arraybackslash}X@{}}\toprule",
        r"Archivo & Categoría & $S_o$ (B) & Licencia & Descripción y procedencia \\ \midrule",
    ]
    for item in corpus:
        lines.append(
            f"\\texttt{{{_tex_esc(item['archivo'])}}} & {_tex_esc(item['categoria'])} & "
            f"{len(item['data']):,} & CC0 & {_tex_esc(item['descripcion'])} \\\\".replace(",", r"\,")
        )
    lines.extend([r"\bottomrule\end{tabularx}\end{table}"])
    (SECTIONS_DIR / "04_tab_corpus.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_sizes_and_metadata_tables() -> None:
    comp = _rows("comparacion_algoritmos.csv")
    lookup = {(r["archivo"], r["algoritmo"]): r for r in comp}
    files = []
    for r in comp:
        if r["archivo"] not in files:
            files.append(r["archivo"])

    lines = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Tamaños totales $S_c$ (B), razón $R$ y ahorro $A$ por archivo y algoritmo (reconstrucción exacta 100\,\%)}\label{tab:tamanos}",
        r"\begin{tabular}{@{}lrrrrrrrrrr@{}}\toprule",
        r"Archivo & $S_o$ & \multicolumn{3}{c}{Huffman canónico} & \multicolumn{3}{c}{RLE binario} & \multicolumn{3}{c}{LZ77 (4 KiB)} \\",
        r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(l){9-11}",
        r" & (B) & $S_c$ & $R$ & $A$ (\%) & $S_c$ & $R$ & $A$ (\%) & $S_c$ & $R$ & $A$ (\%) \\ \midrule",
    ]
    for fname in files:
        h = lookup[(fname, "huffman_canonico")]
        rl = lookup[(fname, "rle")]
        lz = lookup[(fname, "lz77")]
        assert h["exact_match"] == rl["exact_match"] == lz["exact_match"] == "True"
        so = int(h["original_bytes"])
        lines.append(
            f"\\texttt{{{_tex_esc(fname)}}} & {so} & "
            f"{h['total_bytes']} & {float(h['compression_ratio']):.2f} & {float(h['savings_pct']):.1f} & "
            f"{rl['total_bytes']} & {float(rl['compression_ratio']):.2f} & {float(rl['savings_pct']):.1f} & "
            f"{lz['total_bytes']} & {float(lz['compression_ratio']):.2f} & {float(lz['savings_pct']):.1f} \\\\"
        )
    lines.extend([r"\bottomrule\end{tabular}\end{table}"])
    (SECTIONS_DIR / "04_tab_tamanos.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    selected_meta = [
        "03_pocos_bytes.bin",
        "04_unico_simbolo.bin",
        "05_texto_espanol.txt",
        "07_uniforme_256.bin",
        "09_imagen_comprimida.png",
    ]
    lines_m = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Desglose real de encabezado, metadatos y datos codificados (bytes)}\label{tab:metadatos}",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}llrrrrrr@{}}\toprule",
        r"Archivo & Algoritmo & $S_o$ & Encab. & Metadatos & Datos & Relleno (bits) & Total $S_c$ \\ \midrule",
    ]
    for fname in selected_meta:
        for alg_key, alg_lbl in (("huffman_canonico", "Huffman"), ("rle", "RLE"), ("lz77", "LZ77")):
            r = lookup[(fname, alg_key)]
            lines_m.append(
                f"\\texttt{{{_tex_esc(fname)}}} & {alg_lbl} & {r['original_bytes']} & "
                f"{r['header_bytes']} & {r['metadata_bytes']} & {r['data_bytes']} & "
                f"{r['padding_bits']} & {r['total_bytes']} \\\\"
            )
    lines_m.extend([r"\bottomrule\end{tabular}\end{table}"])
    (SECTIONS_DIR / "04_tab_metadatos.tex").write_text("\n".join(lines_m) + "\n", encoding="utf-8")


def render_timings_and_e2e_table() -> None:
    comp = _rows("comparacion_algoritmos.csv")
    e2e = _rows("comparacion_e2e_disco.csv")
    core_lookup = {(r["archivo"], r["algoritmo"]): r for r in comp}
    lines = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Tiempos en núcleo (mín./med./máx., 10 corridas), mediana E2E en disco y memoria pico (\texttt{tracemalloc})}\label{tab:tiempos}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}llrrrrrrrrr@{}}\toprule",
        r"Archivo & Algoritmo & \multicolumn{3}{c}{Compresión núcleo (ms)} & $t_c$ E2E & \multicolumn{3}{c}{Descomp. núcleo (ms)} & $t_d$ E2E & Pico comp. \\",
        r"\cmidrule(lr){3-5}\cmidrule(lr){7-9}",
        r" & & Mín. & Med. & Máx. & (ms) & Mín. & Med. & Máx. & (ms) & (KiB) \\ \midrule",
    ]
    lbls = {"huffman_canonico": "Huffman", "rle": "RLE", "lz77": "LZ77"}
    for row in e2e:
        c = core_lookup[(row["archivo"], row["algoritmo"])]
        c_min = int(c["compression_min_ns"]) / 1e6
        c_med = float(row["core_comp_ms"])
        c_max = int(c["compression_max_ns"]) / 1e6
        d_min = int(c["decompression_min_ns"]) / 1e6
        d_med = float(row["core_decomp_ms"])
        d_max = int(c["decompression_max_ns"]) / 1e6
        pc_kb = int(c["peak_memory_compress_bytes"]) / 1024.0
        lines.append(
            f"\\texttt{{{_tex_esc(row['archivo'])}}} & {lbls[row['algoritmo']]} & "
            f"{c_min:.2f} & {c_med:.2f} & {c_max:.2f} & {float(row['e2e_comp_ms']):.2f} & "
            f"{d_min:.2f} & {d_med:.2f} & {d_max:.2f} & {float(row['e2e_decomp_ms']):.2f} & "
            f"{pc_kb:.1f} \\\\"
        )
    lines.extend([r"\bottomrule\end{tabular}}%", r"\end{table}"])
    (SECTIONS_DIR / "04_tab_tiempos.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def render_huffman_and_lz77_tables() -> None:
    huff = _rows("huffman_entropia.csv")
    lines = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Entropía de Shannon $H(X)$, longitud promedio $L$, eficiencia $\eta$ y efecto de metadatos en Huffman canónico}\label{tab:huffman_entropia}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}lrrrrrrrr@{}}\toprule",
        r"Archivo & Símb. & $H(X)$ & $L$ & $\eta=H/L$ & Flujo teór. (B) & Datos (B) & Enc.+Meta (B) & Total $S_c$ \\ \midrule",
    ]
    for r in huff:
        lines.append(
            f"\\texttt{{{_tex_esc(r['archivo'])}}} & {r['simbolos_distintos']} & "
            f"{float(r['entropy_H']):.4f} & {float(r['avg_length_L']):.4f} & "
            f"{float(r['efficiency_eta']):.4f} & {r['theoretical_payload_bytes']} & "
            f"{r['actual_data_bytes']} & {r['header_plus_metadata_bytes']} & {r['total_bytes']} \\\\"
        )
    lines.extend([r"\bottomrule\end{tabular}}%", r"\end{table}"])
    (SECTIONS_DIR / "04_tab_huffman_entropia.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    sens = _rows("lz77_parametros.csv")
    lines_s = [
        r"\begin{table}[H]\centering\scriptsize",
        r"\caption{Sensibilidad de LZ77 al tamaño de ventana $W$ y longitud máxima de coincidencia}\label{tab:lz77_sens}",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabular}{@{}lrrrrrrr@{}}\toprule",
        r"Archivo & Ventana $W$ & $\text{max\_match}$ & $S_c$ (B) & Ahorro (\%) & Literales & Coincid. & $t_c$ (ms) \\ \midrule",
    ]
    for r in sens:
        lines_s.append(
            f"\\texttt{{{_tex_esc(r['archivo'])}}} & {r['window_size']} & {r['max_match']} & "
            f"{r['total_bytes']} & {float(r['savings_pct']):.2f} & {r['literales']} & "
            f"{r['coincidencias']} & {float(r['compression_median_ms']):.2f} \\\\"
        )
    lines_s.extend([r"\bottomrule\end{tabular}\end{table}"])
    (SECTIONS_DIR / "04_tab_lz77_sensibilidad.tex").write_text("\n".join(lines_s) + "\n", encoding="utf-8")

    exp = _rows("casos_expansion.csv")
    lines_e = [
        r"\begin{table}[H]\centering\footnotesize",
        r"\caption{Casos representativos donde el algoritmo expande el tamaño ($S_c > S_o$)}\label{tab:expansion}",
        r"\begin{tabularx}{\textwidth}{@{}llrrr>{\raggedright\arraybackslash}X@{}}\toprule",
        r"Archivo & Algoritmo & $S_o$ (B) & $S_c$ (B) & Incremento & Causa estructural \\ \midrule",
    ]
    lbls = {"huffman_canonico": "Huffman", "rle": "RLE", "lz77": "LZ77"}
    picks = [
        ("03_pocos_bytes.bin", "huffman_canonico"),
        ("03_pocos_bytes.bin", "rle"),
        ("05_texto_espanol.txt", "rle"),
        ("07_uniforme_256.bin", "huffman_canonico"),
        ("08_aleatorio.bin", "lz77"),
        ("09_imagen_comprimida.png", "huffman_canonico"),
        ("09_imagen_comprimida.png", "rle"),
    ]
    exp_map = {(r["archivo"], r["algoritmo"]): r for r in exp}
    for fname, alg in picks:
        r = exp_map[(fname, alg)]
        lines_e.append(
            f"\\texttt{{{_tex_esc(fname)}}} & {lbls[alg]} & {r['original_bytes']} & "
            f"{r['total_bytes']} & +{r['incremento_bytes']} B & {_tex_esc(r['causa'])} \\\\"
        )
    lines_e.extend([r"\bottomrule\end{tabularx}\end{table}"])
    (SECTIONS_DIR / "04_tab_expansion.tex").write_text("\n".join(lines_e) + "\n", encoding="utf-8")


def render_dynamic_summary() -> None:
    comp = {(r["archivo"], r["algoritmo"]): r for r in _rows("comparacion_algoritmos.csv")}
    huff = {r["archivo"]: r for r in _rows("huffman_entropia.csv")}
    txt_h = comp[("05_texto_espanol.txt", "huffman_canonico")]
    txt_l = comp[("05_texto_espanol.txt", "lz77")]
    txt_r = comp[("05_texto_espanol.txt", "rle")]
    uni_r = comp[("04_unico_simbolo.bin", "rle")]
    rnd_h = comp[("08_aleatorio.bin", "huffman_canonico")]
    png_l = comp[("09_imagen_comprimida.png", "lz77")]
    h_txt = huff["05_texto_espanol.txt"]

    text = (
        "\\noindent\\textbf{Lectura cuantitativa de los resultados.} "
        f"En el texto en español ($S_o={txt_h['original_bytes']}$~B), Huffman alcanza "
        f"$H(X)={float(h_txt['entropy_H']):.4f}$ y $L={float(h_txt['avg_length_L']):.4f}$ bits/símbolo "
        f"($\\eta={float(h_txt['efficiency_eta'])*100:.2f}$\\,\\%), reduciendo el archivo a "
        f"${txt_h['total_bytes']}$~B ({float(txt_h['savings_pct']):.2f}\\,\\% de ahorro), "
        f"mientras LZ77 aprovecha repeticiones de palabras y frases para llegar a "
        f"${txt_l['total_bytes']}$~B ({float(txt_l['savings_pct']):.2f}\\,\\% de ahorro) y RLE lo expande a "
        f"${txt_r['total_bytes']}$~B ({float(txt_r['savings_pct']):.2f}\\,\\%). "
        f"En la entrada homogénea de $32\\,768$~B, RLE logra una razón $R={float(uni_r['compression_ratio']):.2f}$ "
        f"($S_c={uni_r['total_bytes']}$~B, {float(uni_r['savings_pct']):.2f}\\,\\% de ahorro). "
        f"En contraste, en bytes pseudoaleatorios y en el PNG ya comprimido ningún método logra ahorro: "
        f"Huffman añade $+{int(rnd_h['total_bytes']) - int(rnd_h['original_bytes'])}$~B por tabla canónica y "
        f"LZ77 añade $+{int(png_l['total_bytes']) - int(png_l['original_bytes'])}$~B sobre el PNG por banderas de literales.\\par\n"
    )
    (SECTIONS_DIR / "04_analisis_dinamico.tex").write_text(text, encoding="utf-8")


def check_conclusions_word_count() -> None:
    conc = SECTIONS_DIR / "06_conclusiones.tex"
    if not conc.exists():
        return
    raw = conc.read_text(encoding="utf-8")
    # Retirar solo comentarios LaTeX reales (no \% escapados) para contar palabras en prosa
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
    render_corpus_table()
    render_sizes_and_metadata_tables()
    render_timings_and_e2e_table()
    render_huffman_and_lz77_tables()
    render_dynamic_summary()
    check_conclusions_word_count()
    print("Secciones y tablas LaTeX generadas correctamente desde los CSV auditados.")


if __name__ == "__main__":
    render_all()
