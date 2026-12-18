"""Genera tablas y fragmentos LaTeX dinámicos en latex/secciones/ desde python/resultados/."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "python" / "resultados"
SECCIONES_DIR = ROOT / "latex" / "secciones"


def esc(text: object) -> str:
    s = str(text)
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]
    for old, new in repl:
        s = s.replace(old, new)
    return s


def render_all() -> None:
    SECCIONES_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads((RESULTS_DIR / "resumen_completo.json").read_text(encoding="utf-8"))

    # 1. 02_resuelto_1_generado.tex (R1CS)
    r1cs_rows = data["python_resueltos"]["r1cs_rows"]
    lines_r1 = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Verificación fila por fila de tres witnesses en el sistema R1CS de $y = x^2 + x + 5$ módulo $p = 101$.}",
        r"\label{tab:r1cs-witnesses}",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{4.5pt}",
        r"\begin{tabularx}{\textwidth}{X c c c c c}",
        r"\toprule",
        r"Caso evaluado & Witness $\mathbf{w}$ & Fila 0 & Fila 1 & Resultado & Estado \\",
        r"\midrule",
    ]
    for row in r1cs_rows:
        f0 = f"${row['fila0_lhs']} {'=' if row['fila0_ok'] else r'\neq'} {row['fila0_rhs']}$"
        f1 = f"${row['fila1_lhs']} {'=' if row['fila1_ok'] else r'\neq'} {row['fila1_rhs']}$"
        res_list = f"\\texttt{{[{row['fila0_ok']}, {row['fila1_ok']}]}}"
        estado = "Válido" if row["valido_global"] else "Inválido"
        lines_r1.append(
            f"{esc(row['caso'])} & \\texttt{{{esc(row['witness'])}}} & {f0} & {f1} & {res_list} & {estado} \\\\"
        )
    lines_r1.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
    (SECCIONES_DIR / "02_resuelto_1_generado.tex").write_text("\n".join(lines_r1) + "\n", encoding="utf-8")

    # 2. 02_resuelto_2_generado.tex (QAP Z(t))
    qap_rows = data["python_resueltos"]["qap_rows"]
    lines_r2 = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Evaluación del polinomio objetivo $Z(t) = (t-1)(t-2) \equiv 2 + 98t + t^2 \pmod{101}$ para $t \in \{1, 2, 3\}$.}",
        r"\label{tab:qap-eval}",
        r"\small",
        r"\begin{tabular}{cccc}",
        r"\toprule",
        r"Punto $t$ & Valor entero $Z(t)$ & Valor $Z(t) \bmod 101$ & Interpretación QAP \\",
        r"\midrule",
    ]
    for row in qap_rows:
        interp = "Raíz de restricción ($Z(r_i)=0$)" if row["es_raiz"] else "Punto fuera de las restricciones ($Z(t)\\neq 0$)"
        lines_r2.append(f"${row['t']}$ & ${row['Z_t_entero']}$ & ${row['Z_t_mod_101']}$ & {interp} \\\\")
    lines_r2.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    (SECCIONES_DIR / "02_resuelto_2_generado.tex").write_text("\n".join(lines_r2) + "\n", encoding="utf-8")

    # 3. 02_resuelto_3_generado.tex (cuadrado.circom)
    cuad_rows = data["cuadrado"]["pruebas"]
    cinfo = data["cuadrado"]["r1cs_info"]
    lines_r3 = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        rf"\caption{{Ejecución de \texttt{{cuadrado.circom}} (curva \texttt{{{esc(cinfo['curva'])}}}, {cinfo['wires']} señales y {cinfo['restricciones']} restricción R1CS).}}",
        r"\label{tab:cuadrado-pruebas}",
        r"\small",
        r"\begin{tabular}{ccccc}",
        r"\toprule",
        r"Entrada privada $x$ & Salida pública $y$ & Esperado & Vector witness $[1, y, x]$ & Estado \\",
        r"\midrule",
    ]
    for row in cuad_rows:
        lines_r3.append(
            f"${row['entrada_x']}$ & ${row['salida_publica_y']}$ & ${row['esperado_y']}$ & \\texttt{{{esc(row['witness_vector'])}}} & {esc(row['estado'])} \\\\"
        )
    lines_r3.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    (SECCIONES_DIR / "02_resuelto_3_generado.tex").write_text("\n".join(lines_r3) + "\n", encoding="utf-8")

    # 4. 04_tab_pruebas_circom.tex (5 pruebas de diferentes.circom)
    dif_rows = data["diferentes"]["pruebas"]
    dinfo = data["diferentes"]["r1cs_info"]
    lines_dif = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        rf"\caption{{Resultados de las cinco pruebas sobre \texttt{{diferentes.circom}} ({dinfo['wires']} señales y {dinfo['restricciones']} restricciones R1CS compiladas).}}",
        r"\label{tab:diferentes-pruebas}",
        r"\footnotesize",
        r"\begin{tabularx}{\textwidth}{cccX}",
        r"\toprule",
        r"Entrada $(a, b)$ & Estado & Salida pública & Diagnóstico de restricciones \\",
        r"\midrule",
    ]
    for row in dif_rows:
        motivo = row["motivo"]
        if row["resultado_obtenido"] == "FALLA" and row["detalle_error"] and row["detalle_error"] != "Sin error":
            err_clean = row["detalle_error"]
            while err_clean.startswith("Error: "):
                err_clean = err_clean[len("Error: "):]
            motivo = f"{motivo} ({err_clean})"
        lines_dif.append(
            f"$({row['a']}, {row['b']})$ & \\textbf{{{esc(row['resultado_obtenido'])}}} & {esc(row['salida_publica'])} & {esc(motivo)} \\\\"
        )
    lines_dif.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
    (SECCIONES_DIR / "04_tab_pruebas_circom.tex").write_text("\n".join(lines_dif) + "\n", encoding="utf-8")

    # 5. 04_tab_pruebas_groth16.tex
    g16_rows = data["groth16"]["pruebas"]
    lines_g16 = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Resultados de verificación Groth16 válida, pruebas negativas y generación de witness con entradas inválidas.}",
        r"\label{tab:groth16-pruebas}",
        r"\footnotesize",
        r"\begin{tabularx}{\textwidth}{l c c X}",
        r"\toprule",
        r"Prueba ejecutada & Código & Resultado & Salida registrada por \texttt{snarkjs} / \texttt{node} \\",
        r"\midrule",
    ]
    for row in g16_rows:
        out_clean = str(row["salida_snarkjs"])
        while out_clean.startswith("Error: "):
            out_clean = out_clean[len("Error: "):]
        lines_g16.append(
            f"{esc(row['prueba'])} & {row['codigo_salida']} & \\textbf{{{esc(row['resultado'])}}} & \\texttt{{{esc(out_clean)}}} \\\\"
        )
    lines_g16.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
    (SECCIONES_DIR / "04_tab_pruebas_groth16.tex").write_text("\n".join(lines_g16) + "\n", encoding="utf-8")

    # 6. 04_tab_artefactos_tiempos.tex
    art_rows = data["groth16"]["artefactos"]
    t_rows = data["groth16"]["tiempos"]
    t_setup = data["groth16"]["tiempos_setup"]
    lines_at = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Artefactos generados para \texttt{diferentes.circom} y sus tamaños en disco.}",
        r"\label{tab:artefactos-tamanos}",
        r"\small",
        r"\begin{tabularx}{\textwidth}{lrrX}",
        r"\toprule",
        r"Archivo & Tamaño (B) & Tamaño (KiB) & Función en el protocolo \\",
        r"\midrule",
    ]
    for row in art_rows:
        lines_at.append(
            f"\\texttt{{{esc(row['archivo'])}}} & {int(row['bytes']):,} & {float(row['kib']):.3f} & {esc(row['rol'])} \\\\"
        )
    lines_at.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}", ""])

    lines_at.extend(
        [
            r"\begin{table}[H]",
            r"\centering",
            r"\caption{Tiempos de ejecución medidos con \texttt{measure\_command} ($n=5$ repeticiones, mediana en ms) para \texttt{diferentes.circom}.}",
            r"\label{tab:tiempos-groth16}",
            r"\small",
            r"\begin{tabular}{lcccc}",
            r"\toprule",
            r"Etapa medida & Repeticiones & Mínimo (ms) & Mediana (ms) & Máximo (ms) \\",
            r"\midrule",
        ]
    )
    for row in t_rows:
        lines_at.append(
            f"{esc(row['etapa'])} & {row['repeticiones']} & {float(row['min_ms']):.2f} & \\textbf{{{float(row['mediana_ms']):.2f}}} & {float(row['max_ms']):.2f} \\\\"
        )
    lines_at.extend(
        [
            r"\midrule",
            rf"\multicolumn{{5}}{{l}}{{\scriptsize Setup único con \texttt{{pot.ptau}}: setup = {t_setup['setup_ms']:.2f}~ms, contribute = {t_setup['contribute_ms']:.2f}~ms, export vkey = {t_setup['export_vkey_ms']:.2f}~ms.}} \\",
            r"\bottomrule",
            r"\end{tabular}",
            r"\end{table}",
        ]
    )
    (SECCIONES_DIR / "04_tab_artefactos_tiempos.tex").write_text("\n".join(lines_at) + "\n", encoding="utf-8")

    # 7. 04_tab_entorno.tex
    env_rows = data["entorno"]
    lines_env = [
        "% !TEX root = ../main.tex",
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Entorno de ejecución y versiones exactas registradas durante el laboratorio.}",
        r"\label{tab:entorno}",
        r"\small",
        r"\begin{tabular}{ll}",
        r"\toprule",
        r"Componente & Versión / Especificación \\",
        r"\midrule",
    ]
    for row in env_rows:
        lines_env.append(f"{esc(row['componente'])} & \\texttt{{{esc(row['version'])}}} \\\\")
    lines_env.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}"])
    (SECCIONES_DIR / "04_tab_entorno.tex").write_text("\n".join(lines_env) + "\n", encoding="utf-8")
    print("[OK] Tablas y bloques LaTeX generados en latex/secciones/")


if __name__ == "__main__":
    render_all()
