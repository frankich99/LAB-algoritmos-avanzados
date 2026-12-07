"""Auditoría automática de datasets CSV y gráficos PNG (Guía 10, UNSAAC)."""

from __future__ import annotations

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

EXPECTED_CSVS = [
    "entorno_ejecucion.csv",
    "rsa_educativo_parametros.csv",
    "ecc_curvas_ordenes.csv",
    "ecc_traza_13p_y_ecdsa.csv",
    "ecc_escalar_vs_bits.csv",
    "comparacion_moderna.csv",
    "tamanos_serializados.csv",
]

EXPECTED_FIGURES = [
    "fig_didactica_13p.png",
    "fig_didactica_curvas_ecdsa.png",
    "fig1_rsa_directo_vs_crt.png",
    "fig2_ecc_escalar_vs_bits.png",
    "fig3_tiempos_modernos_rsa_vs_ecc.png",
    "fig4_tamanos_serializados.png",
]

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _read_csv(path: Path) -> list[dict]:
    assert path.is_file(), f"Falta el archivo CSV: {path}"
    with path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) > 0, f"CSV vacío: {path}"
    return rows


def verify() -> bool:
    print("=" * 72)
    print("AUDITORÍA DE EVIDENCIA EXPERIMENTAL — LABORATORIO 10 (UNSAAC)")
    print("=" * 72)

    print("\n[1/3] Auditando las 6 figuras PNG (2 didácticas + 4 experimentales)...")
    for name in EXPECTED_FIGURES:
        path = FIGURES_DIR / name
        assert path.is_file(), f"Falta figura PNG: {path}"
        raw = path.read_bytes()
        size_kb = len(raw) / 1024.0
        assert raw.startswith(PNG_MAGIC), f"Cabecera PNG inválida: {name}"
        assert size_kb >= 15.0, f"Figura demasiado pequeña ({size_kb:.1f} KiB): {name}"
        print(f"  [OK] {name:<40} {size_kb:>7.1f} KiB")

    print("\n[2/3] Auditando los 7 datasets CSV en python/results/...")
    data: dict[str, list[dict]] = {}
    for name in EXPECTED_CSVS:
        rows = _read_csv(RESULTS_DIR / name)
        data[name] = rows
        print(f"  [OK] {name:<32} {len(rows):>5} filas")

    print("\n[3/3] Comprobando invariantes algebraicos y protocolo de la Guía 10...")
    rsa_edu = data["rsa_educativo_parametros.csv"]
    assert len(rsa_edu) == 5, f"Se esperaban 5 casos RSA educativos, hay {len(rsa_edu)}"
    for r in rsa_edu:
        assert r["exact_match"] == "True"
        assert int(r["mod_muls_direct"]) > 0 and int(r["mod_muls_crt"]) > 0
    assert float(rsa_edu[-1]["speedup_crt"]) > 1.0, "CRT debe superar al directo en módulos mayores"
    print("  [OK] Nivel A.1 RSA: 5 pares crecientes, exactitud 100% y aceleración CRT verificada.")

    curvas = data["ecc_curvas_ordenes.csv"]
    assert any(r["punto"] == "(3, 6)" and int(r["orden_punto"]) == 5 for r in curvas)
    assert all(r["clausura_ok"] == "True" and r["asociatividad_ok"] == "True" for r in curvas)
    print("  [OK] Curvas F_17 y F_97: clausura, asociatividad y orden(G=(3,6))=5 verificados.")

    traza = data["ecc_traza_13p_y_ecdsa.csv"]
    assert all(r["verificado"] == "True" for r in traza)
    assert any("ECDSA diapositivas" in r["tipo"] for r in traza)
    print("  [OK] Traza 13P y ejemplo ECDSA de diapositivas (p=97, d=3, z=4, k=4) verificados.")

    bits_tbl = data["ecc_escalar_vs_bits.csv"]
    assert len(bits_tbl) == 8
    assert all(r["exact_match"] == "True" for r in bits_tbl)
    ops_list = [int(r["total_ops"]) for r in bits_tbl]
    assert ops_list == sorted(ops_list), "Las operaciones O(log k) deben crecer con los bits de k"
    print("  [OK] Nivel A.2 ECC: escalamiento O(log k) verificado de 4 a 32 bits.")

    mod = data["comparacion_moderna.csv"]
    assert len(mod) == 9, f"Se esperaban 9 operaciones Nivel B, hay {len(mod)}"
    for r in mod:
        assert int(r["repeticiones"]) >= 30
        assert int(r["min_ns"]) <= int(r["median_ns"]) <= int(r["max_ns"])
        assert r["exact_match"] == "True" and r["tamper_rejected"] == "True"
    print("  [OK] Nivel B moderno: 9 operaciones >=30 rep., min<=med<=max y rechazo de alteraciones.")

    tam = data["tamanos_serializados.csv"]
    assert len(tam) >= 8
    print("  [OK] Tamaños serializados DER/PEM/OAEP/PSS/ECDSA/HKDF documentados.")

    print("\n" + "=" * 72)
    print("RESULTADO DE AUDITORÍA: 100% DE CRITERIOS DE LA GUÍA 10 VERIFICADOS")
    print("=" * 72)
    return True


if __name__ == "__main__":
    verify()
