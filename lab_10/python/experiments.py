"""Campaña experimental Nivel A (educativo) y Nivel B (cryptography) (Guía 10, UNSAAC)."""

from __future__ import annotations

import csv
import os
from pathlib import Path
import platform
import secrets
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc
from typing import Callable

import cryptography
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

if __package__:
    from .modern_crypto import (
        ecdh_derive_key,
        ecdsa_p256_sign,
        ecdsa_p256_verify,
        generate_p256_keypair,
        generate_rsa2048_keypair,
        load_ec_public_from_x962,
        measure_serialized_sizes,
        rsa_oaep_decrypt,
        rsa_oaep_encrypt,
        rsa_pss_sign,
        rsa_pss_verify,
    )
    from .public_key_lab import (
        check_curve_group_properties,
        edu_ecdh_exchange,
        edu_ecdsa_sign,
        edu_ecdsa_verify,
        enumerate_curve_points,
        generate_rsa_keypair,
        is_prime,
        modexp_with_stats,
        point_order,
        rsa_decrypt_crt,
        rsa_decrypt_crt_with_stats,
        rsa_decrypt_int,
        rsa_encrypt_int,
        scalar_mult,
        scalar_mult_with_stats,
    )
    from .visualize import plot_13p_didactic, plot_ecdsa_curves_didactic
else:
    from modern_crypto import (
        ecdh_derive_key,
        ecdsa_p256_sign,
        ecdsa_p256_verify,
        generate_p256_keypair,
        generate_rsa2048_keypair,
        load_ec_public_from_x962,
        measure_serialized_sizes,
        rsa_oaep_decrypt,
        rsa_oaep_encrypt,
        rsa_pss_sign,
        rsa_pss_verify,
    )
    from public_key_lab import (
        check_curve_group_properties,
        edu_ecdh_exchange,
        edu_ecdsa_sign,
        edu_ecdsa_verify,
        enumerate_curve_points,
        generate_rsa_keypair,
        is_prime,
        modexp_with_stats,
        point_order,
        rsa_decrypt_crt,
        rsa_decrypt_crt_with_stats,
        rsa_decrypt_int,
        rsa_encrypt_int,
        scalar_mult,
        scalar_mult_with_stats,
    )
    from visualize import plot_13p_didactic, plot_ecdsa_curves_didactic

BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"

REPETITIONS = 30


def _save_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def measure(function: Callable[[], object], repetitions: int = REPETITIONS) -> dict:
    """Metodología exacta de la Sección 10 (Listing 7) con 1 calentamiento previo."""
    _ = function()  # calentamiento fuera del intervalo cronometrado
    times: list[int] = []
    for _ in range(repetitions):
        start = perf_counter_ns()
        _ = function()
        times.append(perf_counter_ns() - start)
    return {
        "min_ns": min(times),
        "median_ns": int(median(times)),
        "max_ns": max(times),
    }


def _measure_peak_memory(function: Callable[[], object]) -> int:
    """Mide memoria pico con tracemalloc fuera de los bloques cronometrados."""
    tracemalloc.start()
    _ = function()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return int(peak)


def _next_prime(start: int) -> int:
    cand = start if start % 2 == 1 else start + 1
    while not is_prime(cand):
        cand += 2
    return cand


def _tamper_bytes(data: bytes) -> bytes:
    return data[:-1] + bytes([data[-1] ^ 0x01])


def record_environment() -> list[dict]:
    rows = [
        {"parametro": "python_version", "valor": platform.python_version()},
        {"parametro": "python_implementation", "valor": platform.python_implementation()},
        {"parametro": "cryptography_version", "valor": cryptography.__version__},
        {"parametro": "os_system", "valor": f"{platform.system()} {platform.release()}"},
        {"parametro": "architecture", "valor": platform.machine()},
        {"parametro": "processor", "valor": platform.processor() or "x86_64"},
        {"parametro": "cpu_count", "valor": str(os.cpu_count() or 1)},
        {"parametro": "repeticiones", "valor": str(REPETITIONS)},
    ]
    _save_csv(RESULTS_DIR / "entorno_ejecucion.csv", rows)
    return rows


def run_rsa_educational_experiments() -> list[dict]:
    """Nivel A.1: pares de primos de tamaño creciente comparando directo vs CRT."""
    specs = [
        ("Diapositiva (8 bits)", 11, 17, 7, 42),
        ("Pequeño (32 bits)", _next_prime((1 << 15) + 19), _next_prime((1 << 15) + 411), 65537, 123456789),
        ("Medio (64 bits)", _next_prime((1 << 31) + 11), _next_prime((1 << 31) + 911), 65537, 987654321012345),
        ("Grande edu. (128 bits)", _next_prime((1 << 63) + 29), _next_prime((1 << 63) + 791), 65537, (1 << 120) + 13579),
        ("Extendido edu. (256 bits)", _next_prime((1 << 127) + 45), _next_prime((1 << 127) + 987), 65537, (1 << 240) + 24680),
    ]
    rows: list[dict] = []
    for label, p, q, e, m in specs:
        pub, priv = generate_rsa_keypair(p, q, e)
        n, _ = pub
        _, d, _, _ = priv
        lam = (p - 1) * (q - 1) // __import__("math").gcd(p - 1, q - 1)
        c = rsa_encrypt_int(m, pub)
        m_dir = rsa_decrypt_int(c, priv)
        m_crt = rsa_decrypt_crt(c, priv)
        assert m_dir == m and m_crt == m

        st_dir = modexp_with_stats(c, d, n)
        st_crt = rsa_decrypt_crt_with_stats(c, priv)
        assert st_dir["result"] == m and st_crt["result"] == m

        t_key = measure(lambda p_=p, q_=q, e_=e: generate_rsa_keypair(p_, q_, e_), REPETITIONS)
        t_enc = measure(lambda m_=m, pub_=pub: rsa_encrypt_int(m_, pub_), REPETITIONS)
        t_dir = measure(lambda c_=c, priv_=priv: rsa_decrypt_int(c_, priv_), REPETITIONS)
        t_crt = measure(lambda c_=c, priv_=priv: rsa_decrypt_crt(c_, priv_), REPETITIONS)

        speedup = t_dir["median_ns"] / max(1, t_crt["median_ns"])
        rows.append({
            "caso": label,
            "p": str(p),
            "q": str(q),
            "n_bits": n.bit_length(),
            "e": e,
            "lambda_bits": lam.bit_length(),
            "m_preview": str(m) if len(str(m)) <= 16 else f"{str(m)[:10]}...({m.bit_length()}b)",
            "c_preview": str(c) if len(str(c)) <= 16 else f"{str(c)[:10]}...({c.bit_length()}b)",
            "keygen_median_ns": t_key["median_ns"],
            "encrypt_median_ns": t_enc["median_ns"],
            "decrypt_direct_min_ns": t_dir["min_ns"],
            "decrypt_direct_median_ns": t_dir["median_ns"],
            "decrypt_direct_max_ns": t_dir["max_ns"],
            "decrypt_crt_min_ns": t_crt["min_ns"],
            "decrypt_crt_median_ns": t_crt["median_ns"],
            "decrypt_crt_max_ns": t_crt["max_ns"],
            "speedup_crt": round(speedup, 2),
            "mod_muls_direct": st_dir["total_mod_muls"],
            "mod_muls_crt": st_crt["total_mod_muls"],
            "exact_match": True,
        })

    _save_csv(RESULTS_DIR / "rsa_educativo_parametros.csv", rows)
    return rows


def run_ecc_curves_and_trace_experiments() -> tuple[list[dict], list[dict], list[dict]]:
    """Nivel A.2: curvas F_17/F_97, traza 13P, ejemplo ECDSA diapositivas y escalar vs bits."""
    # 1. Curvas y órdenes
    curves_rows: list[dict] = []
    curve_specs = [
        ("E(F_17): y^2 = x^3 + 2x + 2", 2, 2, 17, [(5, 1), (6, 3), (0, 6)]),
        ("E(F_97): y^2 = x^3 + 2x + 3", 2, 3, 97, [(3, 6), (80, 87), (0, 10)]),
    ]
    for name, a, b, p, pts in curve_specs:
        disc = (4 * (a**3) + 27 * (b**2)) % p
        all_pts = enumerate_curve_points(a, b, p)
        grp = check_curve_group_properties(a, b, p)
        assert grp["all_ok"]
        for pt in pts:
            ord_pt = point_order(pt, a, p, b=b)
            assert scalar_mult(ord_pt, pt, a, p, b=b) is None
            curves_rows.append({
                "curva": name,
                "p": p,
                "a": a,
                "b": b,
                "discriminante_mod_p": disc,
                "total_puntos_grupo": len(all_pts),
                "punto": f"({pt[0]}, {pt[1]})",
                "orden_punto": ord_pt,
                "clausura_ok": grp["closure_ok"],
                "asociatividad_ok": grp["associativity_ok"],
            })
    _save_csv(RESULTS_DIR / "ecc_curvas_ordenes.csv", curves_rows)

    # 2. Traza 13P y verificación del caso ECDSA diapositivas
    trace_rows: list[dict] = []
    st_13p = scalar_mult_with_stats(13, (5, 1), 2, 17, b=2)
    assert st_13p["result"] == (16, 4)
    for step in st_13p["steps"]:
        trace_rows.append({
            "tipo": "Traza 13P (F_17)",
            "etiqueta": f"Paso {step['paso']} (bit={step['bit']})",
            "operacion": step["accion"],
            "detalle": f"antes={step['punto_antes']} -> despues={step['punto_despues']} ({step['multiplicidad']}P)",
            "verificado": True,
        })

    # Caso ECDSA diapositivas: p=97, y^2=x^3+2x+3, G=(3,6), n=5, d=3, z=4, k=4
    a97, b97, p97, n_ord = 2, 3, 97, 5
    g_pt = (3, 6)
    for mult in (2, 3, 4, 5):
        pt_m = scalar_mult(mult, g_pt, a97, p97, b=b97)
        if mult == 5:
            assert pt_m is None
        trace_rows.append({
            "tipo": "Subgrupo <G> (F_97)",
            "etiqueta": f"{mult}G",
            "operacion": "scalar_mult",
            "detalle": f"{mult}*(3, 6) = {'O (infinito)' if pt_m is None else pt_m}",
            "verificado": True,
        })

    ecdh_res = edu_ecdh_exchange(a97, b97, p97, g_pt, 2, 3)
    assert ecdh_res["match"]
    trace_rows.append({
        "tipo": "ECDH educativo (F_97)",
        "etiqueta": "d_A=2, d_B=3",
        "operacion": "edu_ecdh_exchange",
        "detalle": f"Q_A={ecdh_res['Q_a']}, Q_B={ecdh_res['Q_b']}, secreto={ecdh_res['shared_a']}",
        "verificado": ecdh_res["match"],
    })

    d_ecdsa, z_ecdsa, k_ecdsa = 3, 4, 4
    q_ecdsa = scalar_mult(d_ecdsa, g_pt, a97, p97, b=b97)
    sig = edu_ecdsa_sign(z_ecdsa, d_ecdsa, g_pt, a97, b97, p97, n_ord, k_ecdsa)
    sig_ok = edu_ecdsa_verify(z_ecdsa, sig, q_ecdsa, g_pt, a97, b97, p97, n_ord)
    tamper_z_ok = edu_ecdsa_verify(1, sig, q_ecdsa, g_pt, a97, b97, p97, n_ord)
    tamper_s_ok = edu_ecdsa_verify(z_ecdsa, (sig[0], 1), q_ecdsa, g_pt, a97, b97, p97, n_ord)
    assert sig_ok and not tamper_z_ok and not tamper_s_ok

    trace_rows.append({
        "tipo": "ECDSA diapositivas (F_97)",
        "etiqueta": f"d={d_ecdsa}, z={z_ecdsa}, k={k_ecdsa}",
        "operacion": "sign + verify",
        "detalle": f"Q={q_ecdsa}, firma={sig}, valida={sig_ok}, z=1->{tamper_z_ok}, s=1->{tamper_s_ok}",
        "verificado": True,
    })
    _save_csv(RESULTS_DIR / "ecc_traza_13p_y_ecdsa.csv", trace_rows)

    # 3. Multiplicación escalar vs bits de k (O(log k))
    # Escalares deterministas con densidad ~50% de bits en 1 en curva E(F_97), punto P=(0, 10)
    p_test = (0, 10)
    ord_test = point_order(p_test, a97, p97, b=b97)
    bits_rows: list[dict] = []
    for bits in (4, 8, 12, 16, 20, 24, 28, 32):
        # Patrón alternado con MSB=1 y LSB=1: 1010...1011
        k_val = (1 << (bits - 1)) | int("10" * ((bits - 1) // 2), 2) | 1
        k_val = k_val | (1 << (bits - 1))
        assert k_val.bit_length() == bits
        st = scalar_mult_with_stats(k_val, p_test, a97, p97, b=b97)
        expected_pt = scalar_mult(k_val % ord_test, p_test, a97, p97, b=b97)
        assert st["result"] == expected_pt

        t = measure(lambda kv=k_val: scalar_mult(kv, p_test, a97, p97, b=b97), REPETITIONS)
        bits_rows.append({
            "bits_k": bits,
            "k_hex": hex(k_val),
            "k_dec": k_val,
            "doublings": st["doublings"],
            "additions": st["additions"],
            "total_ops": st["total_ops"],
            "min_ns": t["min_ns"],
            "median_ns": t["median_ns"],
            "max_ns": t["max_ns"],
            "ns_por_bit": round(t["median_ns"] / bits, 1),
            "exact_match": True,
        })
    _save_csv(RESULTS_DIR / "ecc_escalar_vs_bits.csv", bits_rows)
    return curves_rows, trace_rows, bits_rows


def run_modern_crypto_experiments() -> tuple[list[dict], list[dict]]:
    """Nivel B: comparación experimental >= 30 rep. para RSA-2048 y NIST P-256."""
    rsa_priv, rsa_pub = generate_rsa2048_keypair()
    ec_alice_priv, ec_alice_pub = generate_p256_keypair()
    ec_bob_priv, ec_bob_pub = generate_p256_keypair()

    session_key = secrets.token_bytes(32)
    msg_rsa = b"Algoritmos Avanzados"
    msg_ec = b"Firma educativa"

    oaep_ct = rsa_oaep_encrypt(rsa_pub, session_key)
    assert rsa_oaep_decrypt(rsa_priv, oaep_ct) == session_key
    pss_sig = rsa_pss_sign(rsa_priv, msg_rsa)
    assert rsa_pss_verify(rsa_pub, pss_sig, msg_rsa)

    shared_a, key_a = ecdh_derive_key(ec_alice_priv, ec_bob_pub)
    shared_b, key_b = ecdh_derive_key(ec_bob_priv, ec_alice_pub)
    assert shared_a == shared_b and key_a == key_b
    ecdsa_sig = ecdsa_p256_sign(ec_alice_priv, msg_ec)
    assert ecdsa_p256_verify(ec_alice_pub, ecdsa_sig, msg_ec)

    # Pruebas negativas y entrada ECC inválida controlada
    assert not rsa_pss_verify(rsa_pub, pss_sig, _tamper_bytes(msg_rsa))
    assert not rsa_pss_verify(rsa_pub, _tamper_bytes(pss_sig), msg_rsa)
    assert not ecdsa_p256_verify(ec_alice_pub, ecdsa_sig, _tamper_bytes(msg_ec))
    assert not ecdsa_p256_verify(ec_alice_pub, _tamper_bytes(ecdsa_sig), msg_ec)

    oaep_tamper_rejected = False
    try:
        rsa_oaep_decrypt(rsa_priv, _tamper_bytes(oaep_ct))
    except ValueError:
        oaep_tamper_rejected = True
    assert oaep_tamper_rejected

    invalid_ecc_rejected = False
    try:
        load_ec_public_from_x962(b"\x04" + b"\x00" * 64)
    except ValueError:
        invalid_ecc_rejected = True
    assert invalid_ecc_rejected

    sizes = measure_serialized_sizes(rsa_priv, ec_alice_priv, sample_key=session_key, sample_msg=msg_rsa)

    operations = [
        (
            "RSA-2048",
            "RSA KeyGen",
            "Generación de claves",
            "2048 bits, e=65537",
            lambda: generate_rsa2048_keypair(),
            sizes["rsa_public_der_bytes"],
            0,
            True,
        ),
        (
            "RSA-2048",
            "RSA-OAEP Encrypt",
            "Cifrado de clave (32 B)",
            "MGF1-SHA256 / SHA-256",
            lambda: rsa_oaep_encrypt(rsa_pub, session_key),
            sizes["rsa_public_der_bytes"],
            sizes["rsa_oaep_ciphertext_bytes"],
            oaep_tamper_rejected,
        ),
        (
            "RSA-2048",
            "RSA-OAEP Decrypt",
            "Descifrado de clave (32 B)",
            "MGF1-SHA256 / SHA-256",
            lambda: rsa_oaep_decrypt(rsa_priv, oaep_ct),
            sizes["rsa_public_der_bytes"],
            len(session_key),
            oaep_tamper_rejected,
        ),
        (
            "RSA-2048",
            "RSA-PSS Sign",
            "Firma digital",
            "PSS.MAX_LENGTH, SHA-256",
            lambda: rsa_pss_sign(rsa_priv, msg_rsa),
            sizes["rsa_public_der_bytes"],
            sizes["rsa_pss_signature_bytes"],
            True,
        ),
        (
            "RSA-2048",
            "RSA-PSS Verify",
            "Verificación de firma",
            "PSS.MAX_LENGTH, SHA-256",
            lambda: rsa_pss_verify(rsa_pub, pss_sig, msg_rsa),
            sizes["rsa_public_der_bytes"],
            sizes["rsa_pss_signature_bytes"],
            True,
        ),
        (
            "P-256",
            "EC KeyGen (P-256)",
            "Generación de claves",
            "SECP256R1 (256 bits)",
            lambda: generate_p256_keypair(),
            sizes["ec_public_der_bytes"],
            0,
            invalid_ecc_rejected,
        ),
        (
            "P-256",
            "ECDH + HKDF",
            "Acuerdo de claves (32 B)",
            "SECP256R1 + HKDF-SHA256",
            lambda: ecdh_derive_key(ec_alice_priv, ec_bob_pub),
            sizes["ec_public_der_bytes"],
            sizes["hkdf_derived_key_bytes"],
            invalid_ecc_rejected,
        ),
        (
            "P-256",
            "ECDSA Sign",
            "Firma digital",
            "SECP256R1 + SHA-256",
            lambda: ecdsa_p256_sign(ec_alice_priv, msg_ec),
            sizes["ec_public_der_bytes"],
            len(ecdsa_sig),
            True,
        ),
        (
            "P-256",
            "ECDSA Verify",
            "Verificación de firma",
            "SECP256R1 + SHA-256",
            lambda: ecdsa_p256_verify(ec_alice_pub, ecdsa_sig, msg_ec),
            sizes["ec_public_der_bytes"],
            len(ecdsa_sig),
            True,
        ),
    ]

    mod_rows: list[dict] = []
    for esquema, algoritmo, finalidad, parametro, fn, pub_der, art_bytes, tamper_ok in operations:
        t = measure(fn, REPETITIONS)
        peak_mem = _measure_peak_memory(fn)
        mod_rows.append({
            "esquema": esquema,
            "algoritmo": algoritmo,
            "finalidad": finalidad,
            "parametro": parametro,
            "repeticiones": REPETITIONS,
            "min_ns": t["min_ns"],
            "median_ns": t["median_ns"],
            "max_ns": t["max_ns"],
            "median_ms": round(t["median_ns"] / 1e6, 4),
            "peak_memory_bytes": peak_mem,
            "pub_key_der_bytes": pub_der,
            "artifact_bytes": art_bytes,
            "tamper_rejected": tamper_ok,
            "exact_match": True,
        })
    _save_csv(RESULTS_DIR / "comparacion_moderna.csv", mod_rows)

    size_rows = [
        {"esquema": "RSA-2048", "elemento": "Clave pública DER (SPKI)", "bytes": sizes["rsa_public_der_bytes"], "notas": "2048 bits, e=65537"},
        {"esquema": "P-256", "elemento": "Clave pública DER (SPKI)", "bytes": sizes["ec_public_der_bytes"], "notas": "SECP256R1 (~3.2x menor)"},
        {"esquema": "RSA-2048", "elemento": "Clave pública PEM (SPKI)", "bytes": sizes["rsa_public_pem_bytes"], "notas": "Codificación Base64 + cabecera"},
        {"esquema": "P-256", "elemento": "Clave pública PEM (SPKI)", "bytes": sizes["ec_public_pem_bytes"], "notas": "Codificación Base64 + cabecera"},
        {"esquema": "P-256", "elemento": "Punto público X9.62 sin comprimir", "bytes": sizes["ec_public_x962_bytes"], "notas": "0x04 || x (32 B) || y (32 B)"},
        {"esquema": "RSA-2048", "elemento": "Cifrado RSA-OAEP (clave 32 B)", "bytes": sizes["rsa_oaep_ciphertext_bytes"], "notas": "Tamaño fijo igual al módulo (256 B)"},
        {"esquema": "P-256", "elemento": "Secreto ECDH / Clave HKDF", "bytes": sizes["hkdf_derived_key_bytes"], "notas": "Acuerdo de clave simétrica de 256 bits"},
        {"esquema": "RSA-2048", "elemento": "Firma digital RSA-PSS", "bytes": sizes["rsa_pss_signature_bytes"], "notas": "Tamaño fijo de 256 B"},
        {"esquema": "P-256", "elemento": "Firma digital ECDSA (DER)", "bytes": sizes["ecdsa_der_signature_bytes"], "notas": "ASN.1 DER variable (~70-72 B)"},
    ]
    _save_csv(RESULTS_DIR / "tamanos_serializados.csv", size_rows)
    return mod_rows, size_rows


def plot_rsa_direct_vs_crt(rsa_rows: list[dict]) -> Path:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / "fig1_rsa_directo_vs_crt.png"
    labels = [f"{r['n_bits']} b" for r in rsa_rows]
    dir_us = [r["decrypt_direct_median_ns"] / 1e3 for r in rsa_rows]
    crt_us = [r["decrypt_crt_median_ns"] / 1e3 for r in rsa_rows]
    muls_dir = [r["mod_muls_direct"] for r in rsa_rows]
    muls_crt = [r["mod_muls_crt"] for r in rsa_rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.1))
    x = list(range(len(labels)))
    w = 0.35

    b1 = ax1.bar([i - w / 2 for i in x], dir_us, width=w, label="Descifrado directo ($c^d\\ \\mathrm{mod}\\ n$)", color="#1f77b4", edgecolor="#222")
    b2 = ax1.bar([i + w / 2 for i in x], crt_us, width=w, label="Descifrado CRT (Garner)", color="#2ca02c", edgecolor="#222")
    ax1.set_yscale("log")
    ax1.set_xticks(x, labels)
    ax1.set_xlabel("Tamaño del módulo RSA $n = pq$", fontweight="bold")
    ax1.set_ylabel("Tiempo mediano (µs, escala log)", fontweight="bold")
    ax1.set_title("Tiempo de descifrado: directo vs TCR (30 rep.)", fontweight="bold")
    ax1.grid(axis="y", which="both", linestyle="--", alpha=0.45)
    ax1.legend(fontsize=9)
    for idx, bar in enumerate(b2):
        sp = rsa_rows[idx]["speedup_crt"]
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.15, f"{sp:.2f}×", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#14532d")

    m1 = ax2.bar([i - w / 2 for i in x], muls_dir, width=w, label="Mult. modulares directas", color="#d62728", alpha=0.88, edgecolor="#222")
    m2 = ax2.bar([i + w / 2 for i in x], muls_crt, width=w, label="Mult. modulares CRT", color="#f59e0b", alpha=0.92, edgecolor="#222")
    ax2.set_xticks(x, labels)
    ax2.set_xlabel("Tamaño del módulo RSA $n = pq$", fontweight="bold")
    ax2.set_ylabel("Multiplicaciones modulares totales", fontweight="bold")
    ax2.set_title("Costo aritmético en exponenciación binaria", fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.legend(fontsize=9)
    for bar in m1:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 4, f"{int(bar.get_height())}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")
    for bar in m2:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 4, f"{int(bar.get_height())}", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    fig.suptitle("RSA educativo: aceleración del Teorema Chino del Resto frente a descifrado directo", fontsize=13.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    return out


def plot_ecc_scalar_vs_bits(bits_rows: list[dict]) -> Path:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / "fig2_ecc_escalar_vs_bits.png"
    bits = [r["bits_k"] for r in bits_rows]
    med_us = [r["median_ns"] / 1e3 for r in bits_rows]
    min_us = [r["min_ns"] / 1e3 for r in bits_rows]
    max_us = [r["max_ns"] / 1e3 for r in bits_rows]
    dbls = [r["doublings"] for r in bits_rows]
    adds = [r["additions"] for r in bits_rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.0))
    ax1.fill_between(bits, min_us, max_us, color="#93c5fd", alpha=0.35, label="Rango mín.–máx. (30 rep.)")
    ax1.plot(bits, med_us, marker="o", linewidth=2.2, color="#1d4ed8", label="Mediana (µs)")
    for b_val, y_val in zip(bits, med_us):
        ax1.annotate(f"{y_val:.1f}", (b_val, y_val), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8, fontweight="bold")
    ax1.set_xticks(bits)
    ax1.set_xlabel("Longitud binaria del escalar $k$ (bits)", fontweight="bold")
    ax1.set_ylabel("Tiempo de scalar_mult (µs)", fontweight="bold")
    ax1.set_title("Latencia de multiplicación escalar vs. bits de $k$", fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.legend(fontsize=9)

    ax2.bar(bits, dbls, width=2.2, label="Duplicaciones", color="#2563eb", edgecolor="#222")
    ax2.bar(bits, adds, width=2.2, bottom=dbls, label="Sumas adicionales", color="#d97706", edgecolor="#222")
    for b_val, d_val, a_val in zip(bits, dbls, adds):
        ax2.text(b_val, d_val + a_val + 0.8, f"{d_val + a_val}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax2.set_xticks(bits)
    ax2.set_xlabel("Longitud binaria del escalar $k$ (bits)", fontweight="bold")
    ax2.set_ylabel("Operaciones de grupo ($E(\\mathbb{F}_{97})$)", fontweight="bold")
    ax2.set_title("Crecimiento lineal en $\\mathcal{O}(\\log k)$ de doble y suma", fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.45)
    ax2.legend(fontsize=9)

    fig.suptitle("ECC educativa: tiempo y operaciones de grupo frente a la longitud binaria de $k$", fontsize=13.5, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    return out


def plot_modern_timings_chart(mod_rows: list[dict]) -> Path:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / "fig3_tiempos_modernos_rsa_vs_ecc.png"
    labels = [r["algoritmo"] for r in mod_rows]
    med_ms = [r["median_ms"] for r in mod_rows]
    min_ms = [r["min_ns"] / 1e6 for r in mod_rows]
    max_ms = [r["max_ns"] / 1e6 for r in mod_rows]
    colors = ["#1f77b4" if r["esquema"] == "RSA-2048" else "#2ca02c" for r in mod_rows]

    fig, ax = plt.subplots(figsize=(12.6, 5.2))
    x = list(range(len(labels)))
    bars = ax.bar(x, med_ms, width=0.58, color=colors, edgecolor="#222", alpha=0.90)
    yerr_low = [max(0.0, m - lo) for m, lo in zip(med_ms, min_ms)]
    yerr_high = [max(0.0, hi - m) for m, hi in zip(med_ms, max_ms)]
    ax.errorbar(x, med_ms, yerr=[yerr_low, yerr_high], fmt="none", ecolor="#111", elinewidth=1.2, capsize=4)
    ax.set_yscale("log")
    ax.set_xticks(x, labels, rotation=20, ha="right", fontsize=9.2)
    ax.set_ylabel("Tiempo mediano (ms, escala log)", fontweight="bold")
    ax.set_title("Comparativa de latencia (mediana y rango mín.–máx., 30 rep.) por operación y finalidad", fontweight="bold")
    ax.grid(axis="y", which="both", linestyle="--", alpha=0.45)

    for bar, val, hi in zip(bars, med_ms, max_ms):
        ax.text(bar.get_x() + bar.get_width() / 2, hi * 1.15, f"{val:.3f} ms", ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    from matplotlib.patches import Patch
    ax.legend(
        handles=[
            Patch(facecolor="#1f77b4", edgecolor="#222", label="RSA-2048 (KeyGen, OAEP cifrado/descifrado, PSS firma/verif.)"),
            Patch(facecolor="#2ca02c", edgecolor="#222", label="NIST P-256 (KeyGen, ECDH+HKDF acuerdo, ECDSA firma/verif.)"),
        ],
        loc="upper right",
        fontsize=8.6,
    )
    fig.text(0.5, -0.02, "Nota: OAEP cifra claves simétricas y ECDH acuerda secretos derivados; cada primitiva responde a una finalidad distinta.", ha="center", fontsize=8.8, color="#334155")
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    return out


def plot_serialized_sizes_chart(size_rows: list[dict]) -> Path:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / "fig4_tamanos_serializados.png"
    lookup = {(r["esquema"], r["elemento"]): r["bytes"] for r in size_rows}
    cats = ["Clave pública DER", "Clave pública PEM", "Firma digital", "Carga / Salida (32 B)"]
    rsa_vals = [
        lookup[("RSA-2048", "Clave pública DER (SPKI)")],
        lookup[("RSA-2048", "Clave pública PEM (SPKI)")],
        lookup[("RSA-2048", "Firma digital RSA-PSS")],
        lookup[("RSA-2048", "Cifrado RSA-OAEP (clave 32 B)")],
    ]
    ecc_vals = [
        lookup[("P-256", "Clave pública DER (SPKI)")],
        lookup[("P-256", "Clave pública PEM (SPKI)")],
        lookup[("P-256", "Firma digital ECDSA (DER)")],
        lookup[("P-256", "Secreto ECDH / Clave HKDF")],
    ]

    fig, ax = plt.subplots(figsize=(11.4, 5.0))
    x = list(range(len(cats)))
    w = 0.34
    b1 = ax.bar([i - w / 2 for i in x], rsa_vals, width=w, label="RSA-2048 (seguridad ~112 bits)", color="#1f77b4", edgecolor="#222")
    b2 = ax.bar([i + w / 2 for i in x], ecc_vals, width=w, label="NIST P-256 (seguridad ~128 bits)", color="#2ca02c", edgecolor="#222")
    ax.set_xticks(x, cats, fontsize=9.8, fontweight="bold")
    ax.set_ylabel("Tamaño serializado (bytes)", fontweight="bold")
    ax.set_title("Tamaños serializados reales: RSA-2048 frente a NIST P-256 (SECP256R1)", fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.legend(fontsize=9.2)
    for bar in b1:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 8, f"{int(bar.get_height())} B", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    for bar in b2:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 8, f"{int(bar.get_height())} B", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax.set_ylim(0, max(rsa_vals) * 1.15)
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    return out


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    record_environment()
    rsa_rows = run_rsa_educational_experiments()
    _curves_rows, _trace_rows, bits_rows = run_ecc_curves_and_trace_experiments()
    mod_rows, size_rows = run_modern_crypto_experiments()

    p_d1 = plot_13p_didactic()
    p_d2 = plot_ecdsa_curves_didactic()
    p_e1 = plot_rsa_direct_vs_crt(rsa_rows)
    p_e2 = plot_ecc_scalar_vs_bits(bits_rows)
    p_e3 = plot_modern_timings_chart(mod_rows)
    p_e4 = plot_serialized_sizes_chart(size_rows)
    print(f"Experimentos completados ({REPETITIONS} rep.). Figuras: {p_d1.name}, {p_d2.name}, {p_e1.name}, {p_e2.name}, {p_e3.name}, {p_e4.name}")


if __name__ == "__main__":
    main()
