"""Implementación educativa de witness, R1CS, intuición QAP y medición de comandos.

Laboratorio N.º 11 - Algoritmos Avanzados (UNSAAC, 2026-II).
Módulo base con las funciones mínimas especificadas en la guía:
- evaluate_witness(x, y)
- build_r1cs_example()
- verify_r1cs(A, B, C, witness, modulus)
- target_polynomial(roots, modulus=None)
- evaluate_polynomial(coefficients, t, modulus)
- measure_command(command, cwd=None)
"""

from __future__ import annotations

from subprocess import run
from time import perf_counter_ns
from typing import Iterable, Sequence

DEFAULT_MODULUS = 101


def evaluate_witness(x: int, y: int) -> list[int]:
    """Construye el vector witness ordenado w = [1, x, v1, y] para y = x^2 + x + 5."""
    v1 = x * x
    return [1, x, v1, y]


def build_r1cs_example() -> tuple[list[list[int]], list[list[int]], list[list[int]]]:
    """Construye las matrices R1CS (A, B, C) para y = x^2 + x + 5.

    Orden fijo del witness: w = [1, x, v1, y]
    Restricción 0: x * x = v1
    Restricción 1: (v1 + x + 5) * 1 = y
    """
    A = [
        [0, 1, 0, 0],
        [5, 1, 1, 0],
    ]
    B = [
        [0, 1, 0, 0],
        [1, 0, 0, 0],
    ]
    C = [
        [0, 0, 1, 0],
        [0, 0, 0, 1],
    ]
    return A, B, C


def dot(row: Sequence[int], w: Sequence[int], p: int) -> int:
    """Producto interno modular (row · w) mod p."""
    return sum(a * b for a, b in zip(row, w)) % p


def verify_r1cs(
    A: Sequence[Sequence[int]],
    B: Sequence[Sequence[int]],
    C: Sequence[Sequence[int]],
    witness: Sequence[int],
    modulus: int = DEFAULT_MODULUS,
) -> list[bool]:
    """Verifica fila por fila si (A_i · w)(B_i · w) ≡ (C_i · w) (mod modulus)."""
    assert len(A) == len(B) == len(C), "A, B y C deben tener el mismo número de filas"
    assert all(
        len(row) == len(witness) for matrix in (A, B, C) for row in matrix
    ), "Cada fila debe coincidir con la longitud del witness"

    results: list[bool] = []
    for a, b, c in zip(A, B, C):
        lhs = (dot(a, witness, modulus) * dot(b, witness, modulus)) % modulus
        rhs = dot(c, witness, modulus)
        results.append(lhs == rhs)
    return results


def poly_mul(a: Sequence[int], b: Sequence[int], p: int | None = None) -> list[int]:
    """Multiplica dos polinomios representados en orden ascendente de potencias."""
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            val = out[i + j] + ai * bj
            out[i + j] = val % p if p is not None else val
    return out


def target_polynomial(roots: Iterable[int], modulus: int | None = None) -> list[int]:
    """Construye el polinomio objetivo Z(t) = prod_{r in roots} (t - r).

    Si se indica `modulus`, reduce los coeficientes módulo `modulus`.
    Los coeficientes se devuelven en orden ascendente: [c0, c1, ..., cd].
    """
    coeffs = [1]
    for root in roots:
        constant = (-root) % modulus if modulus is not None else -root
        coeffs = poly_mul(coeffs, [constant, 1], modulus)
    return coeffs


def evaluate_polynomial(coefficients: Sequence[int], t: int, modulus: int = DEFAULT_MODULUS) -> int:
    """Evalúa un polinomio en el punto t módulo `modulus` usando el esquema de Horner."""
    result = 0
    for coefficient in reversed(coefficients):
        result = (result * t + coefficient) % modulus
    return result


def measure_command(command: Sequence[str], cwd: str | None = None) -> dict[str, object]:
    """Ejecuta un comando externo y mide su tiempo real en milisegundos."""
    start = perf_counter_ns()
    result = run(command, capture_output=True, text=True, cwd=cwd)
    elapsed = perf_counter_ns() - start
    return {
        "returncode": result.returncode,
        "elapsed_ms": elapsed / 1_000_000,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
