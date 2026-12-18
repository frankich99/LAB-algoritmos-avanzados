"""Verificador integral de entregables, casos mínimos y conteo de palabras de conclusiones."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "python" / "resultados"
LATEX_DIR = ROOT / "latex"
SALIDA_DIF = ROOT / "circuitos" / "salida" / "diferentes"


def count_latex_words(tex_path: Path) -> int:
    text = tex_path.read_text(encoding="utf-8")
    # Quitar comentarios
    lines = [re.sub(r"(?<!\\)%.*$", "", ln) for ln in text.splitlines()]
    clean = "\n".join(lines)
    # Quitar encabezados de sección/etiquetas/comandos de formato manteniendo contenido textual
    clean = re.sub(r"\\section\*?\{[^}]*\}", " ", clean)
    clean = re.sub(r"\\subsection\*?\{[^}]*\}", " ", clean)
    clean = re.sub(r"\\label\{[^}]*\}", " ", clean)
    clean = re.sub(r"\\(?:texttt|textbf|textit|emph|mathrm)\{([^}]*)\}", r"\1", clean)
    clean = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", clean)
    clean = re.sub(r"[{}~$^_\\]", " ", clean)
    words = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9]+(?:[-'][A-Za-zÁÉÍÓÚáéíóúÑñ0-9]+)*", clean)
    return len(words)


def main() -> int:
    errors: list[str] = []

    # 1. Verificar archivos requeridos
    required_files = [
        ROOT / "python" / "zkp_lab.py",
        ROOT / "python" / "pruebas_zkp.py",
        ROOT / "python" / "ejercicios_resueltos.py",
        ROOT / "python" / "experimentos.py",
        ROOT / "python" / "graficar.py",
        ROOT / "python" / "generar_reporte.py",
        ROOT / "circuitos" / "cuadrado.circom",
        ROOT / "circuitos" / "diferentes.circom",
        ROOT / "circuitos" / "pot.ptau",
        ROOT / "circuitos" / "ejecutar_groth16.ps1",
        SALIDA_DIF / "diferentes.r1cs",
        SALIDA_DIF / "witness.wtns",
        SALIDA_DIF / "diferentes_final.zkey",
        SALIDA_DIF / "verification_key.json",
        SALIDA_DIF / "proof.json",
        SALIDA_DIF / "public.json",
        SALIDA_DIF / "public_alterado.json",
        SALIDA_DIF / "proof_alterado.json",
        RESULTS_DIR / "resumen_completo.json",
        RESULTS_DIR / "r1cs_witnesses.csv",
        RESULTS_DIR / "qap_evaluacion.csv",
        RESULTS_DIR / "circom_cuadrado.csv",
        RESULTS_DIR / "circom_diferentes.csv",
        RESULTS_DIR / "groth16_pruebas.csv",
        RESULTS_DIR / "tiempos_groth16.csv",
        RESULTS_DIR / "artefactos_tamanos.csv",
        RESULTS_DIR / "entorno_ejecucion.csv",
    ]
    for path in required_files:
        if not path.exists():
            errors.append(f"Falta archivo obligatorio: {path.relative_to(ROOT)}")

    # 2. Verificar casos mínimos de prueba en resultados
    if (RESULTS_DIR / "resumen_completo.json").exists():
        res = json.loads((RESULTS_DIR / "resumen_completo.json").read_text(encoding="utf-8"))
        r1cs = res["python_resueltos"]["r1cs_rows"]
        if not (r1cs[0]["valido_global"] and not r1cs[1]["fila0_ok"] and r1cs[2]["fila0_ok"] and not r1cs[2]["fila1_ok"]):
            errors.append("Falló validación de los 3 witnesses R1CS.")

        qap = res["python_resueltos"]["qap_rows"]
        if [row["Z_t_mod_101"] for row in qap] != [0, 0, 2]:
            errors.append("Falló validación de Z(t) en t=1,2,3.")

        cuad = res["cuadrado"]["pruebas"]
        if [(row["entrada_x"], row["salida_publica_y"]) for row in cuad] != [(3, 9), (4, 16)]:
            errors.append("Falló validación de cuadrado.circom para x=3 y x=4.")

        dif = res["diferentes"]["pruebas"]
        esperados = [("1", "0", "PASA"), ("0", "1", "PASA"), ("1", "1", "FALLA"), ("0", "0", "FALLA"), ("2", "0", "FALLA")]
        obtenidos = [(r["a"], r["b"], r["resultado_obtenido"]) for r in dif]
        if obtenidos != esperados:
            errors.append(f"Pruebas diferentes.circom no coinciden: {obtenidos}")

        g16 = res["groth16"]["pruebas"]
        if g16[0]["resultado"] != "ACEPTADA (OK!)":
            errors.append("La verificación Groth16 válida no fue aceptada.")
        if "RECHAZADA" not in g16[1]["resultado"] or "RECHAZADA" not in g16[2]["resultado"]:
            errors.append("Las verificaciones negativas de Groth16 no fueron rechazadas.")

        for t_row in res["groth16"]["tiempos"]:
            if int(t_row["repeticiones"]) < 5:
                errors.append(f"Menos de 5 repeticiones en {t_row['etapa']}.")

    # 3. Verificar conteo de palabras en conclusiones (250 a 350 palabras)
    concl_tex = LATEX_DIR / "secciones" / "06_conclusiones.tex"
    if concl_tex.exists():
        wc = count_latex_words(concl_tex)
        print(f"Conteo de palabras en 06_conclusiones.tex: {wc}")
        if not (250 <= wc <= 350):
            errors.append(f"Conclusiones fuera de rango [250, 350]: {wc} palabras.")

    # 4. Verificar que exista SOLO UN PDF generado (latex/main.pdf) y que tenga <= 25 páginas
    pdf_files = [p for p in ROOT.rglob("*.pdf") if p.name != "Guia 11.pdf" and ".venv" not in p.parts]
    print(f"PDFs generados encontrados: {[str(p.relative_to(ROOT)) for p in pdf_files]}")
    if len(pdf_files) != 1 or pdf_files[0] != LATEX_DIR / "main.pdf":
        errors.append(f"Debe existir únicamente latex/main.pdf, se encontró: {pdf_files}")
    else:
        try:
            import pymupdf

            doc = pymupdf.open(pdf_files[0])
            num_pages = len(doc)
            doc.close()
            print(f"Páginas en latex/main.pdf: {num_pages}")
            if num_pages > 25:
                errors.append(f"latex/main.pdf supera el límite de 25 páginas ({num_pages}).")
        except Exception as exc:
            errors.append(f"No se pudo inspeccionar páginas de latex/main.pdf: {exc}")

    # 5. Verificar notebook Colab
    colab_nb = ROOT / "colab" / "grupo 5 guia 11.ipynb"
    if not colab_nb.exists():
        errors.append("Falta notebook Colab: colab/grupo 5 guia 11.ipynb")

    if errors:
        print("\n[FALLOS DETECTADOS]")
        for e in errors:
            print(" -", e)
        return 1

    print("\n[OK] Todos los entregables, casos mínimos, conteo de palabras y límite de páginas están conformes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
