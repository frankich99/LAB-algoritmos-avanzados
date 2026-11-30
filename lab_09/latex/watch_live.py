#!/usr/bin/env python3
"""Vigilante en tiempo real (Live Auto-Compiler) para el informe LaTeX de Lab 09."""

from datetime import datetime
import os
import subprocess
import time


def obtener_tiempos_archivos(directorio: str) -> dict[str, float]:
    tiempos = {}
    archivos = ["main.tex"]
    sec_dir = os.path.join(directorio, "secciones")
    if os.path.exists(sec_dir):
        for fname in os.listdir(sec_dir):
            if fname.endswith(".tex"):
                archivos.append(os.path.join("secciones", fname))
    for rel in archivos:
        full = os.path.join(directorio, rel)
        if os.path.exists(full):
            tiempos[rel] = os.path.getmtime(full)
    return tiempos


def recompilar(directorio: str) -> None:
    hora = datetime.now().strftime("%H:%M:%S")
    print(f"\n[{hora}] Cambio detectado en el informe. Recompilando PDF...")
    cmd = ["pdflatex", "-interaction=nonstopmode", "main.tex"]
    p = subprocess.run(cmd, cwd=directorio, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode("latin-1", errors="replace")
    if p.returncode == 0 and ("Rerun to get" in out or "undefined references" in out):
        p = subprocess.run(cmd, cwd=directorio, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode("latin-1", errors="replace")
    if p.returncode == 0:
        pdf_path = os.path.join(directorio, "main.pdf")
        if os.path.exists(pdf_path):
            print(f"[{hora}] [OK] PDF actualizado: main.pdf ({os.path.getsize(pdf_path)/1024:.1f} KiB)")
    else:
        print(f"[{hora}] [AVISO] pdflatex reportó errores:")
        for line in [l for l in out.splitlines() if l.startswith("!") or "Error" in l][:5]:
            print(f"   -> {line}")


def main() -> None:
    directorio = os.path.dirname(os.path.abspath(__file__))
    print("Vigilante de Compilación en Vivo (Lab 09 - Grupo 5). Ctrl+C para detener.")
    recompilar(directorio)
    prev = obtener_tiempos_archivos(directorio)
    try:
        while True:
            time.sleep(1.2)
            curr = obtener_tiempos_archivos(directorio)
            if any(f not in prev or curr[f] > prev[f] for f in curr):
                recompilar(directorio)
                prev = curr
    except KeyboardInterrupt:
        print("\nVigilante detenido.")


if __name__ == "__main__":
    main()
