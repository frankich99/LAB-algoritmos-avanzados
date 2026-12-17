"""Ejecución reproducible de los ejercicios resueltos 1 y 2 (Python: R1CS y QAP).

Guarda resultados en python/resultados/r1cs_witnesses.csv y qap_evaluacion.csv.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from zkp_lab import (
    DEFAULT_MODULUS,
    build_r1cs_example,
    dot,
    evaluate_polynomial,
    evaluate_witness,
    target_polynomial,
    verify_r1cs,
)

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "python" / "resultados"


def run_resueltos_python() -> dict[str, object]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    p = DEFAULT_MODULUS
    A, B, C = build_r1cs_example()

    w_auto = evaluate_witness(3, 17)
    assert w_auto == [1, 3, 9, 17]

    casos_witness = [
        ("Válido (x=3, v1=9, y=17)", [1, 3, 9, 17]),
        ("Inválido en fila 0 (v1=8 != 3^2)", [1, 3, 8, 16]),
        ("Inválido en fila 1 (4^2+4+5=25 != 17)", [1, 4, 16, 17]),
    ]

    r1cs_rows: list[dict[str, object]] = []
    for descripcion, w in casos_witness:
        res = verify_r1cs(A, B, C, w, p)
        lhs0 = (dot(A[0], w, p) * dot(B[0], w, p)) % p
        rhs0 = dot(C[0], w, p)
        lhs1 = (dot(A[1], w, p) * dot(B[1], w, p)) % p
        rhs1 = dot(C[1], w, p)
        r1cs_rows.append(
            {
                "caso": descripcion,
                "witness": str(w),
                "fila0_lhs": lhs0,
                "fila0_rhs": rhs0,
                "fila0_ok": res[0],
                "fila1_lhs": lhs1,
                "fila1_rhs": rhs1,
                "fila1_ok": res[1],
                "valido_global": all(res),
            }
        )

    assert r1cs_rows[0]["valido_global"] is True
    assert r1cs_rows[1]["fila0_ok"] is False
    assert r1cs_rows[2]["fila0_ok"] is True and r1cs_rows[2]["fila1_ok"] is False

    with (RESULTS_DIR / "r1cs_witnesses.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(r1cs_rows[0].keys()))
        writer.writeheader()
        writer.writerows(r1cs_rows)

    # Ejercicio resuelto 2: Polinomio objetivo QAP
    raices = [1, 2]
    Z_mod = target_polynomial(raices, p)
    Z_int = target_polynomial(raices)
    assert Z_mod == [2, 98, 1]

    qap_rows: list[dict[str, object]] = []
    for t in [1, 2, 3]:
        val_mod = evaluate_polynomial(Z_mod, t, p)
        val_int = (t - 1) * (t - 2)
        qap_rows.append(
            {
                "t": t,
                "Z_t_entero": val_int,
                "Z_t_mod_101": val_mod,
                "es_raiz": val_mod == 0,
            }
        )

    assert [r["Z_t_mod_101"] for r in qap_rows] == [0, 0, 2]

    with (RESULTS_DIR / "qap_evaluacion.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(qap_rows[0].keys()))
        writer.writeheader()
        writer.writerows(qap_rows)

    summary = {
        "modulus": p,
        "A": A,
        "B": B,
        "C": C,
        "r1cs_rows": r1cs_rows,
        "qap_roots": raices,
        "Z_int": Z_int,
        "Z_mod": Z_mod,
        "qap_rows": qap_rows,
    }
    (RESULTS_DIR / "python_resueltos.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary


if __name__ == "__main__":
    data = run_resueltos_python()
    print("=== Resuelto 1: R1CS (p = 101) ===")
    for row in data["r1cs_rows"]:
        print(f"  {row['witness']} -> [{row['fila0_ok']}, {row['fila1_ok']}] ({row['caso']})")
    print("=== Resuelto 2: Polinomio objetivo QAP ===")
    print(f"  Z(t) mod 101 = {data['Z_mod']} (entero: {data['Z_int']})")
    for row in data["qap_rows"]:
        print(f"  Z({row['t']}) = {row['Z_t_mod_101']} (mod 101) | raiz={row['es_raiz']}")
