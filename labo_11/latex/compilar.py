"""Compila latex/main.tex -> latex/main.pdf actualizando figuras y tablas dinámicas."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

LATEX_DIR = Path(__file__).resolve().parent
ROOT_DIR = LATEX_DIR.parent
RESULTS_DIR = ROOT_DIR / "python" / "resultados"
PY_FIG_DIR = ROOT_DIR / "python" / "figuras"
LATEX_FIG_DIR = LATEX_DIR / "figuras"


def main() -> int:
    key_csv = RESULTS_DIR / "tiempos_groth16.csv"
    if not key_csv.exists():
        print(f"[ERROR] Falta {key_csv}. Ejecuta primero python/experimentos.py.")
        return 1

    LATEX_FIG_DIR.mkdir(parents=True, exist_ok=True)
    if PY_FIG_DIR.exists():
        for png in PY_FIG_DIR.glob("*.png"):
            shutil.copy2(png, LATEX_FIG_DIR / png.name)

    render_script = ROOT_DIR / "python" / "generar_reporte.py"
    if render_script.exists():
        r = subprocess.run([sys.executable, str(render_script)], cwd=ROOT_DIR)
        if r.returncode != 0:
            print("[ERROR] Falló python/generar_reporte.py")
            return 1

    log_path = LATEX_DIR / "compilacion.log"
    full_log: list[str] = []
    for paso in range(1, 4):
        proc = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=LATEX_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        full_log.append(f"=== PASADA {paso} (rc={proc.returncode}) ===\n{out}")
        if proc.returncode != 0:
            log_path.write_text("\n".join(full_log), encoding="utf-8", errors="replace")
            print(f"[ERROR] pdflatex falló en pasada {paso}. Revisa {log_path}")
            errs = [ln for ln in out.splitlines() if ln.startswith("!") or "Error" in ln][:10]
            print("\n".join(errs))
            return 1
        if paso >= 2 and "Rerun to get" not in out and "undefined references" not in out:
            break

    log_path.write_text("\n".join(full_log), encoding="utf-8", errors="replace")
    pdf_path = LATEX_DIR / "main.pdf"
    if not pdf_path.exists():
        print("[ERROR] No se generó latex/main.pdf")
        return 1

    print(f"[OK] Informe compilado correctamente: {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
