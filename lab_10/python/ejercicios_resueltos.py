"""Tres ejercicios resueltos de la sección 8 de la Guía 10 (UNSAAC)."""

from __future__ import annotations

import math

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

if __package__:
    from .public_key_lab import (
        egcd,
        generate_rsa_keypair,
        inverse_mod,
        is_on_curve,
        point_add,
        point_neg,
        point_order,
        rsa_decrypt_crt,
        rsa_decrypt_int,
        rsa_encrypt_int,
        scalar_mult,
    )
else:
    from public_key_lab import (
        egcd,
        generate_rsa_keypair,
        inverse_mod,
        is_on_curve,
        point_add,
        point_neg,
        point_order,
        rsa_decrypt_crt,
        rsa_decrypt_int,
        rsa_encrypt_int,
        scalar_mult,
    )


def resuelto_1() -> dict:
    """RSA educativo (p=11, q=17, e=7, m=42) con descifrado directo y TCR."""
    p, q, e, mensaje = 11, 17, 7, 42
    lambda_n = math.lcm(p - 1, q - 1)
    g, x_bezout, _ = egcd(e, lambda_n)
    assert g == 1 and (e * x_bezout) % lambda_n == 1
    assert inverse_mod(e, lambda_n) == 23

    public_key, private_key = generate_rsa_keypair(p, q, e)
    assert public_key == (187, 7)
    assert private_key == (187, 23, 11, 17)

    c = rsa_encrypt_int(mensaje, public_key)
    m = rsa_decrypt_int(c, private_key)
    crt = rsa_decrypt_crt(c, private_key)
    assert c == 15
    assert m == 42
    assert crt == 42
    assert m == crt

    n, e_pub = public_key
    _, d, _, _ = private_key
    return {
        "p": p,
        "q": q,
        "n": n,
        "lambda_n": lambda_n,
        "e": e_pub,
        "d": d,
        "mensaje": mensaje,
        "cifrado": c,
        "descifrado_directo": m,
        "descifrado_crt": crt,
        "coincide_crt": m == crt,
    }


def resuelto_2() -> dict:
    """Grupo de puntos sobre E: y^2 = x^3 + 2x + 2 (mod 17) con P=(5, 1)."""
    a, b, p = 2, 2, 17
    P = (5, 1)
    en_curva = is_on_curve(P, a, b, p)
    assert en_curva

    neg_P = point_neg(P, p)
    assert neg_P == (5, 16)
    assert point_add(P, None, a, p, b=b) == P

    doble_P = point_add(P, P, a, p, b=b)
    triple_P = scalar_mult(3, P, a, p, b=b)
    P_mas_neg_P = point_add(P, neg_P, a, p, b=b)
    assert doble_P == (6, 3)
    assert scalar_mult(2, P, a, p, b=b) == doble_P
    assert triple_P == (10, 6)
    assert P_mas_neg_P is None

    orden_P = point_order(P, a, p, b=b)
    assert scalar_mult(orden_P, P, a, p, b=b) is None

    return {
        "curva": f"y^2 = x^3 + {a}x + {b} (mod {p})",
        "P": P,
        "en_curva": en_curva,
        "opuesto_P": neg_P,
        "P_mas_opuesto": P_mas_neg_P,
        "2P": doble_P,
        "3P": triple_P,
        "orden_P": orden_P,
    }


def resuelto_3() -> dict:
    """RSA-2048 OAEP/PSS y P-256 ECDH+HKDF/ECDSA con cryptography.hazmat."""
    # Listing 5: RSA-OAEP y RSA-PSS mediante biblioteca
    private = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public = private.public_key()
    rsa_message = b"Algoritmos Avanzados"

    ciphertext = public.encrypt(
        rsa_message,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    restored = private.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    oaep_ok = restored == rsa_message
    assert oaep_ok

    rsa_signature = private.sign(
        rsa_message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    public.verify(
        rsa_signature,
        rsa_message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    pss_ok = True

    # Listing 6: ECDH + HKDF y ECDSA mediante biblioteca
    alice = ec.generate_private_key(ec.SECP256R1())
    bob = ec.generate_private_key(ec.SECP256R1())

    shared_a = alice.exchange(ec.ECDH(), bob.public_key())
    shared_b = bob.exchange(ec.ECDH(), alice.public_key())
    assert shared_a == shared_b

    key_a = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"lab10-ecdh",
    ).derive(shared_a)
    key_b = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"lab10-ecdh",
    ).derive(shared_b)
    ecdh_hkdf_ok = (shared_a == shared_b) and (key_a == key_b)
    assert ecdh_hkdf_ok

    ecdsa_message = b"Firma educativa"
    ecdsa_signature = alice.sign(ecdsa_message, ec.ECDSA(hashes.SHA256()))
    alice.public_key().verify(
        ecdsa_signature,
        ecdsa_message,
        ec.ECDSA(hashes.SHA256()),
    )
    ecdsa_ok = True

    assert len(ciphertext) == 256
    assert len(rsa_signature) == 256
    assert len(key_a) == 32

    return {
        "oaep_ok": oaep_ok,
        "pss_ok": pss_ok,
        "ecdh_hkdf_ok": ecdh_hkdf_ok,
        "ecdsa_ok": ecdsa_ok,
        "rsa_oaep_cifrado_bytes": len(ciphertext),
        "rsa_pss_firma_bytes": len(rsa_signature),
        "ecdh_secreto_bytes": len(shared_a),
        "hkdf_clave_bytes": len(key_a),
        "ecdsa_firma_bytes": len(ecdsa_signature),
    }


def main() -> None:
    for number, func in enumerate((resuelto_1, resuelto_2, resuelto_3), 1):
        print(f"Resuelto {number}: {func()}")


if __name__ == "__main__":
    main()
