#!/usr/bin/env python3
"""Compila el informe de la Guía 09 con pdflatex tras regenerar evidencias reales."""

import shutil
import subprocess
import sys
from pathlib import Path


def compilar() -> bool:
    base = Path(__file__).resolve().parent
    root = base.parent
    results_dir = root / "python" / "results"
    figures_dir = root / "python" / "figures"
    latex_figures = base / "figuras"

    if not (results_dir / "comparacion_algoritmos.csv").exists():
        print("Faltan resultados CSV: ejecute primero python/experiments.py")
        return False

    latex_figures.mkdir(parents=True, exist_ok=True)
    for png in figures_dir.glob("*.png"):
        shutil.copy2(png, latex_figures / png.name)

    render_script = root / "python" / "render_report.py"
    res = subprocess.run([sys.executable, str(render_script)], cwd=root, check=False)
    if res.returncode:
        print("Error al generar las secciones y tablas LaTeX en render_report.py")
        return False

    command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]
    for run in range(1, 4):
        try:
            process = subprocess.run(
                command, cwd=base, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
            )
        except FileNotFoundError:
            print("pdflatex no está disponible en PATH")
            return False
        (base / "compilacion.log").write_bytes(process.stdout)
        output = process.stdout.decode("utf-8", errors="replace")
        if process.returncode:
            print(f"Error en pasada {run}; ver latex/compilacion.log")
            print(output[-1800:])
            return False
        print(f"Pasada {run}/3: correcta")
        if run >= 2 and "Rerun to get" not in output and "undefined references" not in output:
            break

    pdf = base / "main.pdf"
    if not pdf.exists():
        print("No se generó main.pdf")
        return False
    print(f"Informe generado: {pdf} ({pdf.stat().st_size / 1024:.1f} KiB)")
    return True


if __name__ == "__main__":
    sys.exit(0 if compilar() else 1)
