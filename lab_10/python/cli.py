"""Interfaz de línea de comandos para RSA/ECC educativos y modernos (Guía 10, UNSAAC)."""

from __future__ import annotations

import argparse
from dataclasses import asdict, is_dataclass
import json
import math
import sys
from time import perf_counter_ns
from typing import Any

if __package__:
    from . import modern_crypto, public_key_lab
else:
    import modern_crypto
    import public_key_lab


def _to_jsonable(value: Any) -> Any:
    """Convierte recursivamente tuplas, dataclasses y bytes a tipos JSON."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, bytes):
        return value.hex()
    if is_dataclass(value) and not isinstance(value, type):
        return _to_jsonable(asdict(value))
    if isinstance(value, (tuple, list)):
        return [_to_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _to_jsonable(v) for k, v in value.items()}
    return str(value)


def _format_point_text(point: tuple[int, int] | None) -> str:
    if point is None:
        return "O (infinito)"
    return f"({point[0]}, {point[1]})"


def _format_point_json(point: tuple[int, int] | None) -> list[int] | None:
    if point is None:
        return None
    return [int(point[0]), int(point[1])]


def _emit(payload: dict[str, Any], as_json: bool, lines: list[str]) -> None:
    if as_json:
        print(json.dumps(_to_jsonable(payload), indent=2, ensure_ascii=False))
    else:
        print("\n".join(lines))


def _tamper_bytes(data: bytes) -> bytes:
    """Altera de forma determinista el último byte (o agrega un byte si está vacío)."""
    if not data:
        return b"\x01"
    return data[:-1] + bytes([data[-1] ^ 0x01])


def _extract_attr_or_key(obj: Any, names: tuple[str, ...], default: Any = None) -> Any:
    if isinstance(obj, dict):
        for name in names:
            if name in obj:
                return obj[name]
        return default
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    return default


def _unpack_scalar_stats(raw: Any) -> tuple[tuple[int, int] | None, int, int, list[Any]]:
    """Normaliza la salida de ``scalar_mult_with_stats`` ante tuplas, dicts o dataclasses."""
    if isinstance(raw, tuple):
        point = raw[0]
        if len(raw) == 2:
            meta = raw[1]
            doublings = int(_extract_attr_or_key(meta, ("doublings", "duplicaciones"), 0))
            additions = int(_extract_attr_or_key(meta, ("additions", "sumas"), 0))
            trace = list(
                _extract_attr_or_key(meta, ("steps", "trace", "traza", "pasos"), [])
            )
            return point, doublings, additions, trace
        if len(raw) == 3:
            return point, int(raw[1]), int(raw[2]), []
        if len(raw) >= 4:
            return point, int(raw[1]), int(raw[2]), list(raw[3])
    point = _extract_attr_or_key(raw, ("point", "resultado", "result", "punto"))
    doublings = int(_extract_attr_or_key(raw, ("doublings", "duplicaciones"), 0))
    additions = int(_extract_attr_or_key(raw, ("additions", "sumas"), 0))
    trace = list(_extract_attr_or_key(raw, ("steps", "trace", "traza", "pasos"), []))
    return point, doublings, additions, trace


def _unpack_signature(sig: Any) -> tuple[int, int]:
    if isinstance(sig, dict):
        return int(sig["r"]), int(sig["s"])
    r, s = sig
    return int(r), int(s)


def cmd_rsa(args: argparse.Namespace) -> int:
    """Ejecuta generación de claves, cifrado, descifrado directo y CRT educativos."""
    public_key, private_key = public_key_lab.generate_rsa_keypair(args.p, args.q, args.e)
    n, e = public_key
    _, d, p, q = private_key
    lam = math.lcm(p - 1, q - 1)

    ciphertext = public_key_lab.rsa_encrypt_int(args.m, public_key)
    decrypted_direct = public_key_lab.rsa_decrypt_int(ciphertext, private_key)
    decrypted_crt = public_key_lab.rsa_decrypt_crt(ciphertext, private_key)
    match = (
        decrypted_direct == args.m
        and decrypted_crt == args.m
        and decrypted_direct == decrypted_crt
    )

    payload = {
        "p": p,
        "q": q,
        "n": n,
        "lambda_n": lam,
        "e": e,
        "d": d,
        "ed_mod_lambda": (e * d) % lam,
        "m": args.m,
        "ciphertext": ciphertext,
        "decrypted_direct": decrypted_direct,
        "decrypted_crt": decrypted_crt,
        "match": match,
    }
    lines = [
        f"[RSA educativo] p={p}, q={q}, n={n}, lambda(n)={lam}, e={e}, d={d}",
        f"  ed mod lambda(n) = {payload['ed_mod_lambda']}",
        f"  m={args.m} -> c={ciphertext} -> directo={decrypted_direct}, CRT={decrypted_crt}",
        f"  Coincidencia exacta: {'OK' if match else 'FALLO'}",
    ]
    _emit(payload, args.json, lines)
    return 0 if match else 1


def cmd_ecc(args: argparse.Namespace) -> int:
    """Verifica pertenencia, calcula kP con traza y determina el orden de P."""
    point = (args.x, args.y)
    on_curve = bool(public_key_lab.is_on_curve(point, args.a, args.b, args.p))
    if not on_curve:
        payload = {
            "curve": {"a": args.a, "b": args.b, "p": args.p},
            "point": _format_point_json(point),
            "on_curve": False,
            "k": args.k,
        }
        _emit(
            payload,
            args.json,
            [
                f"[ECC educativo] E: y^2 = x^3 + {args.a}x + {args.b} (mod {args.p})",
                f"  El punto {_format_point_text(point)} NO pertenece a la curva.",
            ],
        )
        return 1

    raw_stats = public_key_lab.scalar_mult_with_stats(
        args.k, point, args.a, args.p, b=args.b
    )
    result_point, doublings, additions, trace = _unpack_scalar_stats(raw_stats)
    direct_point = public_key_lab.scalar_mult(args.k, point, args.a, args.p, b=args.b)
    order = public_key_lab.point_order(point, args.a, args.p, b=args.b)
    result_on_curve = bool(
        public_key_lab.is_on_curve(result_point, args.a, args.b, args.p)
    )
    consistent = (result_point == direct_point) and result_on_curve

    payload = {
        "curve": {"a": args.a, "b": args.b, "p": args.p},
        "point": _format_point_json(point),
        "on_curve": on_curve,
        "k": args.k,
        "result": _format_point_json(result_point),
        "result_on_curve": result_on_curve,
        "doublings": doublings,
        "additions": additions,
        "trace": trace,
        "order": order,
        "consistent": consistent,
    }
    lines = [
        f"[ECC educativo] E: y^2 = x^3 + {args.a}x + {args.b} (mod {args.p})",
        f"  P = {_format_point_text(point)} (en curva: OK, orden(P) = {order})",
        f"  {args.k}P = {_format_point_text(result_point)} "
        f"(duplicaciones={doublings}, sumas={additions}, en curva={'OK' if result_on_curve else 'FALLO'})",
    ]
    if trace:
        lines.append(f"  Traza ({len(trace)} pasos):")
        for step in trace:
            if isinstance(step, dict) and {"paso", "acum_despues"} <= step.keys():
                lines.append(
                    f"    paso {step['paso']} (bit={step.get('bit', '-')}, "
                    f"sumando={_format_point_text(step.get('sumando'))}, "
                    f"dup={step.get('duplicacion', False)}): "
                    f"{_format_point_text(step.get('acum_antes'))} -> "
                    f"{_format_point_text(step.get('acum_despues'))}"
                )
            else:
                lines.append(f"    {_to_jsonable(step)}")
    _emit(payload, args.json, lines)
    return 0 if consistent else 1


def cmd_slides_ecdsa(args: argparse.Namespace) -> int:
    """Reproduce el caso ECDSA de diapositivas sobre E(F_97) y prueba alteraciones."""
    p, a, b = 97, 2, 3
    g_point = (3, 6)
    n, d, z, k = 5, 3, 4, 4

    g_on_curve = bool(public_key_lab.is_on_curve(g_point, a, b, p))
    multiples = {
        m: public_key_lab.scalar_mult(m, g_point, a, p, b=b)
        for m in (2, 3, 4, 5)
    }
    order_g = public_key_lab.point_order(g_point, a, p, b=b)
    q_point = public_key_lab.scalar_mult(d, g_point, a, p, b=b)

    sig = public_key_lab.edu_ecdsa_sign(z, d, g_point, a, b, p, n, k)
    r, s = _unpack_signature(sig)
    valid = bool(public_key_lab.edu_ecdsa_verify(z, sig, q_point, g_point, a, b, p, n))

    z_tampered = 1 if z != 1 else 2
    valid_tampered_z = bool(
        public_key_lab.edu_ecdsa_verify(
            z_tampered, sig, q_point, g_point, a, b, p, n
        )
    )
    # Se evita n - s porque en ECDSA (r, n - s) también verifica (-R)_x == R_x.
    s_tampered = next(
        (cand for cand in range(1, n) if cand not in (s, n - s)),
        (s % n) + 1,
    )
    valid_tampered_s = bool(
        public_key_lab.edu_ecdsa_verify(
            z, (r, s_tampered), q_point, g_point, a, b, p, n
        )
    )

    all_ok = (
        g_on_curve
        and multiples[5] is None
        and order_g == n
        and valid
        and not valid_tampered_z
        and not valid_tampered_s
    )

    payload = {
        "curve": {"a": a, "b": b, "p": p},
        "G": _format_point_json(g_point),
        "G_on_curve": g_on_curve,
        "n": n,
        "order_G": order_g,
        "d": d,
        "Q": _format_point_json(q_point),
        "z": z,
        "k": k,
        "multiples": {f"{m}G": _format_point_json(pt) for m, pt in multiples.items()},
        "signature": {"r": r, "s": s},
        "valid": valid,
        "tamper_z": {"z": z_tampered, "valid": valid_tampered_z, "rejected": not valid_tampered_z},
        "tamper_s": {"s": s_tampered, "valid": valid_tampered_s, "rejected": not valid_tampered_s},
        "ok": all_ok,
    }
    lines = [
        f"[ECDSA diapositivas] E: y^2 = x^3 + {a}x + {b} (mod {p}), G={_format_point_text(g_point)}, n={n}",
        f"  2G={_format_point_text(multiples[2])}, 3G={_format_point_text(multiples[3])}, "
        f"4G={_format_point_text(multiples[4])}, 5G={_format_point_text(multiples[5])} (orden={order_g})",
        f"  d={d}, Q=dG={_format_point_text(q_point)}, z={z}, k={k} -> firma (r, s)=({r}, {s})",
        f"  Verificación original: {'VALIDA' if valid else 'INVALIDA'}",
        f"  Alterando z->{z_tampered}: {'RECHAZADA' if not valid_tampered_z else 'ACEPTADA'}",
        f"  Alterando s->{s_tampered}: {'RECHAZADA' if not valid_tampered_s else 'ACEPTADA'}",
    ]
    _emit(payload, args.json, lines)
    return 0 if all_ok else 1


def cmd_modern_rsa(args: argparse.Namespace) -> int:
    """Ejecuta RSA-2048 OAEP y PSS en tiempo real mediante ``cryptography``."""
    msg_bytes = args.message.encode("utf-8")

    t0 = perf_counter_ns()
    priv, pub = modern_crypto.generate_rsa2048_keypair()
    t_keygen = perf_counter_ns() - t0

    t0 = perf_counter_ns()
    ciphertext = modern_crypto.rsa_oaep_encrypt(pub, msg_bytes)
    t_enc = perf_counter_ns() - t0

    t0 = perf_counter_ns()
    restored = modern_crypto.rsa_oaep_decrypt(priv, ciphertext)
    t_dec = perf_counter_ns() - t0

    t0 = perf_counter_ns()
    signature = modern_crypto.rsa_pss_sign(priv, msg_bytes)
    t_sign = perf_counter_ns() - t0

    t0 = perf_counter_ns()
    pss_valid = modern_crypto.rsa_pss_verify(pub, signature, msg_bytes)
    t_verify = perf_counter_ns() - t0

    oaep_match = restored == msg_bytes
    tamper_info: dict[str, Any] = {"tested": False}
    tamper_ok = True
    if args.tamper:
        tampered_msg_valid = modern_crypto.rsa_pss_verify(
            pub, signature, _tamper_bytes(msg_bytes)
        )
        tampered_sig_valid = modern_crypto.rsa_pss_verify(
            pub, _tamper_bytes(signature), msg_bytes
        )
        tampered_ct_rejected = False
        try:
            modern_crypto.rsa_oaep_decrypt(priv, _tamper_bytes(ciphertext))
        except ValueError:
            tampered_ct_rejected = True

        tamper_ok = (
            not tampered_msg_valid
            and not tampered_sig_valid
            and tampered_ct_rejected
        )
        tamper_info = {
            "tested": True,
            "tampered_message_valid": tampered_msg_valid,
            "tampered_signature_valid": tampered_sig_valid,
            "tampered_ciphertext_rejected": tampered_ct_rejected,
            "all_rejected": tamper_ok,
        }

    ok = oaep_match and pss_valid and tamper_ok
    payload = {
        "scheme": "RSA-2048 (OAEP + PSS)",
        "key_size_bits": priv.key_size,
        "message_bytes": len(msg_bytes),
        "ciphertext_bytes": len(ciphertext),
        "signature_bytes": len(signature),
        "oaep_roundtrip_ok": oaep_match,
        "pss_valid": pss_valid,
        "timings_ns": {
            "keygen": t_keygen,
            "oaep_encrypt": t_enc,
            "oaep_decrypt": t_dec,
            "pss_sign": t_sign,
            "pss_verify": t_verify,
        },
        "tamper": tamper_info,
        "ok": ok,
    }
    lines = [
        f"[RSA-2048 moderno] mensaje={len(msg_bytes)} B, cifrado_OAEP={len(ciphertext)} B, firma_PSS={len(signature)} B",
        f"  OAEP ida/vuelta: {'OK' if oaep_match else 'FALLO'} | PSS verificación: {'VALIDA' if pss_valid else 'INVALIDA'}",
        f"  Tiempos (ns): keygen={t_keygen}, enc={t_enc}, dec={t_dec}, sign={t_sign}, verify={t_verify}",
    ]
    if args.tamper:
        lines.append(
            f"  Prueba de alteración (--tamper): "
            f"msg_alterado={'RECHAZADO' if not tamper_info['tampered_message_valid'] else 'ACEPTADO'}, "
            f"firma_alterada={'RECHAZADA' if not tamper_info['tampered_signature_valid'] else 'ACEPTADA'}, "
            f"cifrado_alterado={'RECHAZADO' if tamper_info['tampered_ciphertext_rejected'] else 'ACEPTADO'}"
        )
    _emit(payload, args.json, lines)
    return 0 if ok else 1


def cmd_modern_ecc(args: argparse.Namespace) -> int:
    """Ejecuta ECDH+HKDF y ECDSA sobre NIST P-256 en tiempo real."""
    msg_bytes = args.message.encode("utf-8")

    t0 = perf_counter_ns()
    alice_priv, alice_pub = modern_crypto.generate_p256_keypair()
    t_keygen = perf_counter_ns() - t0
    bob_priv, bob_pub = modern_crypto.generate_p256_keypair()

    t0 = perf_counter_ns()
    shared_a, key_a = modern_crypto.ecdh_derive_key(alice_priv, bob_pub)
    t_ecdh = perf_counter_ns() - t0
    shared_b, key_b = modern_crypto.ecdh_derive_key(bob_priv, alice_pub)
    ecdh_match = (shared_a == shared_b) and (key_a == key_b)

    t0 = perf_counter_ns()
    signature = modern_crypto.ecdsa_p256_sign(alice_priv, msg_bytes)
    t_sign = perf_counter_ns() - t0

    t0 = perf_counter_ns()
    ecdsa_valid = modern_crypto.ecdsa_p256_verify(alice_pub, signature, msg_bytes)
    t_verify = perf_counter_ns() - t0

    tamper_info: dict[str, Any] = {"tested": False}
    tamper_ok = True
    if args.tamper:
        tampered_msg_valid = modern_crypto.ecdsa_p256_verify(
            alice_pub, signature, _tamper_bytes(msg_bytes)
        )
        tampered_sig_valid = modern_crypto.ecdsa_p256_verify(
            alice_pub, _tamper_bytes(signature), msg_bytes
        )
        invalid_point_rejected = False
        try:
            modern_crypto.load_ec_public_from_x962(b"\x04" + b"\x00" * 64)
        except ValueError:
            invalid_point_rejected = True

        tamper_ok = (
            not tampered_msg_valid
            and not tampered_sig_valid
            and invalid_point_rejected
        )
        tamper_info = {
            "tested": True,
            "tampered_message_valid": tampered_msg_valid,
            "tampered_signature_valid": tampered_sig_valid,
            "invalid_x962_point_rejected": invalid_point_rejected,
            "all_rejected": tamper_ok,
        }

    ok = ecdh_match and ecdsa_valid and tamper_ok
    payload = {
        "curve": "SECP256R1 (P-256)",
        "key_size_bits": alice_priv.curve.key_size,
        "message_bytes": len(msg_bytes),
        "shared_secret_bytes": len(shared_a),
        "derived_key_bytes": len(key_a),
        "derived_key_hex_prefix": key_a[:8].hex(),
        "ecdh_match": ecdh_match,
        "signature_der_bytes": len(signature),
        "ecdsa_valid": ecdsa_valid,
        "timings_ns": {
            "keygen": t_keygen,
            "ecdh_hkdf": t_ecdh,
            "ecdsa_sign": t_sign,
            "ecdsa_verify": t_verify,
        },
        "tamper": tamper_info,
        "ok": ok,
    }
    lines = [
        f"[ECC P-256 moderno] secreto_ECDH={len(shared_a)} B, clave_HKDF={len(key_a)} B, firma_DER={len(signature)} B",
        f"  Acuerdo ECDH+HKDF: {'OK' if ecdh_match else 'FALLO'} (prefijo={key_a[:8].hex()}...) | "
        f"ECDSA: {'VALIDA' if ecdsa_valid else 'INVALIDA'}",
        f"  Tiempos (ns): keygen={t_keygen}, ecdh+hkdf={t_ecdh}, sign={t_sign}, verify={t_verify}",
    ]
    if args.tamper:
        lines.append(
            f"  Prueba de alteración (--tamper): "
            f"msg_alterado={'RECHAZADO' if not tamper_info['tampered_message_valid'] else 'ACEPTADO'}, "
            f"firma_alterada={'RECHAZADA' if not tamper_info['tampered_signature_valid'] else 'ACEPTADA'}, "
            f"punto_X962_invalido={'RECHAZADO' if tamper_info['invalid_x962_point_rejected'] else 'ACEPTADO'}"
        )
    _emit(payload, args.json, lines)
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    """Construye el parser CLI con los subcomandos de la Guía 10."""
    parser = argparse.ArgumentParser(
        description="CLI de RSA y curvas elípticas (Guía 10, UNSAAC)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_rsa = sub.add_parser(
        "rsa", help="RSA educativo: generación, cifrado, descifrado directo y CRT"
    )
    p_rsa.add_argument("-p", "--p", type=int, default=11, help="Primer primo p (defecto: 11)")
    p_rsa.add_argument("-q", "--q", type=int, default=17, help="Segundo primo q (defecto: 17)")
    p_rsa.add_argument("-e", "--e", type=int, default=7, help="Exponente público e (defecto: 7)")
    p_rsa.add_argument("-m", "--m", type=int, default=42, help="Mensaje entero 0 <= m < n (defecto: 42)")
    p_rsa.add_argument("--json", action="store_true", help="Salida en formato JSON")
    p_rsa.set_defaults(func=cmd_rsa)

    p_ecc = sub.add_parser(
        "ecc", help="ECC educativo: pertenencia, kP con traza y orden de P"
    )
    p_ecc.add_argument("-a", "--a", type=int, default=2, help="Coeficiente a de Weierstrass (defecto: 2)")
    p_ecc.add_argument("-b", "--b", type=int, default=2, help="Coeficiente b de Weierstrass (defecto: 2)")
    p_ecc.add_argument("-p", "--p", type=int, default=17, help="Primo del campo F_p (defecto: 17)")
    p_ecc.add_argument("--x", type=int, default=5, help="Coordenada x de P (defecto: 5)")
    p_ecc.add_argument("--y", type=int, default=1, help="Coordenada y de P (defecto: 1)")
    p_ecc.add_argument("-k", "--k", type=int, default=13, help="Escalar k (defecto: 13)")
    p_ecc.add_argument("--json", action="store_true", help="Salida en formato JSON")
    p_ecc.set_defaults(func=cmd_ecc)

    p_slides = sub.add_parser(
        "slides-ecdsa",
        help="Reproduce y verifica el caso ECDSA de diapositivas sobre E(F_97)",
    )
    p_slides.add_argument("--json", action="store_true", help="Salida en formato JSON")
    p_slides.set_defaults(func=cmd_slides_ecdsa)

    p_mrsa = sub.add_parser(
        "modern-rsa",
        help="RSA-2048 OAEP + PSS mediante cryptography (máx. ~190 B para OAEP-SHA256)",
    )
    p_mrsa.add_argument(
        "--message",
        default="Algoritmos Avanzados",
        help="Mensaje UTF-8 a cifrar y firmar (defecto: 'Algoritmos Avanzados')",
    )
    p_mrsa.add_argument(
        "--tamper",
        action="store_true",
        help="Comprueba rechazo ante mensaje, firma o texto cifrado alterados",
    )
    p_mrsa.add_argument("--json", action="store_true", help="Salida en formato JSON")
    p_mrsa.set_defaults(func=cmd_modern_rsa)

    p_mecc = sub.add_parser(
        "modern-ecc",
        help="NIST P-256: acuerdo ECDH+HKDF y firma ECDSA mediante cryptography",
    )
    p_mecc.add_argument(
        "--message",
        default="Algoritmos Avanzados",
        help="Mensaje UTF-8 a firmar con ECDSA (defecto: 'Algoritmos Avanzados')",
    )
    p_mecc.add_argument(
        "--tamper",
        action="store_true",
        help="Comprueba rechazo ante mensaje, firma o punto X9.62 alterados",
    )
    p_mecc.add_argument("--json", action="store_true", help="Salida en formato JSON")
    p_mecc.set_defaults(func=cmd_modern_ecc)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
