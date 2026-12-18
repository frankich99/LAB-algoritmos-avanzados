"""Compilador en vivo para latex/main.tex."""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

LATEX_DIR = Path(__file__).resolve().parent


def collect_mtimes() -> dict[Path, float]:
    files = [LATEX_DIR / "main.tex", *sorted((LATEX_DIR / "secciones").glob("*.tex"))]
    return {f: f.stat().st_mtime for f in files if f.exists()}


def compile_once() -> None:
    cmd = ["pdflatex", "-interaction=nonstopmode", "main.tex"]
    proc = subprocess.run(cmd, cwd=LATEX_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    if "Rerun to get" in out or "undefined references" in out:
        proc = subprocess.run(cmd, cwd=LATEX_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    pdf = LATEX_DIR / "main.pdf"
    if proc.returncode == 0 and pdf.exists():
        print(f"[OK] main.pdf actualizado ({pdf.stat().st_size / 1024:.1f} KiB)")
    else:
        errs = [ln for ln in out.splitlines() if ln.startswith("!") or "Error" in ln][:5]
        print("[ERROR] Falló compilación:", "\n".join(errs))


def main() -> None:
    print("Observando cambios en latex/main.tex y latex/secciones/*.tex...")
    last = collect_mtimes()
    compile_once()
    while True:
        time.sleep(1.2)
        current = collect_mtimes()
        if current != last:
            last = current
            compile_once()


if __name__ == "__main__":
    main()
