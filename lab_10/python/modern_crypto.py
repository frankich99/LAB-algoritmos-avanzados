"""Esquemas criptográficos modernos mediante ``cryptography.hazmat`` (Guía 10, UNSAAC).

Este módulo encapsula exclusivamente primitivas y esquemas estandarizados de la
biblioteca ``cryptography``:
- Cifrado de claves / mensajes cortos con RSA-OAEP (MGF1-SHA256 + SHA256).
- Firma digital con RSA-PSS (MGF1-SHA256 + PSS.MAX_LENGTH + SHA256).
- Acuerdo de claves ECDH sobre P-256 (SECP256R1) y derivación HKDF-SHA256.
- Firma digital ECDSA sobre P-256 con SHA-256.
- Medición de tamaños serializados reales (DER/PEM, cifrados, firmas y claves).

Advertencia: nunca implemente manualmente OAEP, PSS, ECDH ni ECDSA para uso
productivo; utilice siempre bibliotecas criptográficas mantenidas y auditadas.
"""

from __future__ import annotations

import secrets
from typing import TypeVar

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

__all__ = [
    "generate_rsa2048_keypair",
    "rsa_oaep_encrypt",
    "rsa_oaep_decrypt",
    "rsa_pss_sign",
    "rsa_pss_verify",
    "generate_p256_keypair",
    "ecdh_derive_key",
    "ecdsa_p256_sign",
    "ecdsa_p256_verify",
    "measure_serialized_sizes",
    "load_ec_public_from_x962",
]

_T = TypeVar("_T")


def _ensure_bytes(value: object, name: str) -> bytes:
    if not isinstance(value, bytes):
        raise TypeError(f"{name} debe ser de tipo bytes, no {type(value).__name__}")
    return value


def _ensure_int(value: object, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}")
    return value


def _ensure_instance(value: object, expected_type: type[_T], name: str) -> _T:
    if not isinstance(value, expected_type):
        raise TypeError(
            f"{name} debe ser instancia de {expected_type.__name__}, "
            f"no {type(value).__name__}"
        )
    return value


def _oaep_padding() -> padding.OAEP:
    """Construye la configuración estándar RSA-OAEP con SHA-256."""
    return padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    )


def _pss_padding() -> padding.PSS:
    """Construye la configuración estándar RSA-PSS con SHA-256 y sal máxima."""
    return padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH,
    )


def _serialize_public_der_pem(
    public_key: rsa.RSAPublicKey | ec.EllipticCurvePublicKey,
) -> tuple[bytes, bytes]:
    """Serializa una clave pública en SubjectPublicKeyInfo (DER y PEM)."""
    der = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return der, pem


def generate_rsa2048_keypair(
    public_exponent: int = 65537,
    key_size: int = 2048,
) -> tuple[rsa.RSAPrivateKey, rsa.RSAPublicKey]:
    """Genera un par de claves RSA modernas (por defecto 2048 bits, e=65537)."""
    _ensure_int(public_exponent, "public_exponent")
    _ensure_int(key_size, "key_size")
    private_key = rsa.generate_private_key(
        public_exponent=public_exponent,
        key_size=key_size,
    )
    return private_key, private_key.public_key()


def rsa_oaep_encrypt(public_key: rsa.RSAPublicKey, message: bytes) -> bytes:
    """Cifra ``message`` con RSA-OAEP (MGF1-SHA256, SHA-256, label=None)."""
    _ensure_instance(public_key, rsa.RSAPublicKey, "public_key")
    _ensure_bytes(message, "message")
    return public_key.encrypt(message, _oaep_padding())


def rsa_oaep_decrypt(private_key: rsa.RSAPrivateKey, ciphertext: bytes) -> bytes:
    """Descifra ``ciphertext`` con RSA-OAEP (MGF1-SHA256, SHA-256, label=None)."""
    _ensure_instance(private_key, rsa.RSAPrivateKey, "private_key")
    _ensure_bytes(ciphertext, "ciphertext")
    return private_key.decrypt(ciphertext, _oaep_padding())


def rsa_pss_sign(private_key: rsa.RSAPrivateKey, message: bytes) -> bytes:
    """Firma ``message`` mediante RSA-PSS con SHA-256 y ``PSS.MAX_LENGTH``."""
    _ensure_instance(private_key, rsa.RSAPrivateKey, "private_key")
    _ensure_bytes(message, "message")
    return private_key.sign(message, _pss_padding(), hashes.SHA256())


def rsa_pss_verify(
    public_key: rsa.RSAPublicKey,
    signature: bytes,
    message: bytes,
) -> bool:
    """Verifica una firma RSA-PSS; retorna ``False`` si es inválida."""
    _ensure_instance(public_key, rsa.RSAPublicKey, "public_key")
    _ensure_bytes(signature, "signature")
    _ensure_bytes(message, "message")
    try:
        public_key.verify(signature, message, _pss_padding(), hashes.SHA256())
    except InvalidSignature:
        return False
    return True


def generate_p256_keypair() -> tuple[ec.EllipticCurvePrivateKey, ec.EllipticCurvePublicKey]:
    """Genera un par de claves elípticas sobre la curva NIST P-256 (SECP256R1)."""
    private_key = ec.generate_private_key(ec.SECP256R1())
    return private_key, private_key.public_key()


def ecdh_derive_key(
    private_key: ec.EllipticCurvePrivateKey,
    peer_public_key: ec.EllipticCurvePublicKey,
    info: bytes = b"lab10-ecdh",
    length: int = 32,
) -> tuple[bytes, bytes]:
    """Ejecuta ECDH y deriva una clave simétrica con HKDF-SHA256.

    Retorna ``(shared_secret, derived_key)``.
    """
    _ensure_instance(private_key, ec.EllipticCurvePrivateKey, "private_key")
    _ensure_instance(peer_public_key, ec.EllipticCurvePublicKey, "peer_public_key")
    _ensure_bytes(info, "info")
    _ensure_int(length, "length")
    if length <= 0:
        raise ValueError("length debe ser un entero positivo")
    shared_secret = private_key.exchange(ec.ECDH(), peer_public_key)
    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=length,
        salt=None,
        info=info,
    ).derive(shared_secret)
    return shared_secret, derived_key


def ecdsa_p256_sign(private_key: ec.EllipticCurvePrivateKey, message: bytes) -> bytes:
    """Firma ``message`` usando ECDSA con SHA-256 (codificación ASN.1 DER)."""
    _ensure_instance(private_key, ec.EllipticCurvePrivateKey, "private_key")
    _ensure_bytes(message, "message")
    return private_key.sign(message, ec.ECDSA(hashes.SHA256()))


def ecdsa_p256_verify(
    public_key: ec.EllipticCurvePublicKey,
    signature: bytes,
    message: bytes,
) -> bool:
    """Verifica una firma ECDSA-SHA256; retorna ``False`` si es inválida."""
    _ensure_instance(public_key, ec.EllipticCurvePublicKey, "public_key")
    _ensure_bytes(signature, "signature")
    _ensure_bytes(message, "message")
    try:
        public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
    except InvalidSignature:
        return False
    return True


def measure_serialized_sizes(
    rsa_private: rsa.RSAPrivateKey,
    ec_private: ec.EllipticCurvePrivateKey,
    sample_key: bytes | None = None,
    sample_msg: bytes = b"Algoritmos Avanzados",
) -> dict[str, int]:
    """Mide en bytes los tamaños serializados reales de claves, cifrados y firmas."""
    _ensure_instance(rsa_private, rsa.RSAPrivateKey, "rsa_private")
    _ensure_instance(ec_private, ec.EllipticCurvePrivateKey, "ec_private")
    _ensure_bytes(sample_msg, "sample_msg")
    key_material = (
        secrets.token_bytes(32)
        if sample_key is None
        else _ensure_bytes(sample_key, "sample_key")
    )

    rsa_public = rsa_private.public_key()
    ec_public = ec_private.public_key()

    rsa_der, rsa_pem = _serialize_public_der_pem(rsa_public)
    ec_der, ec_pem = _serialize_public_der_pem(ec_public)
    ec_x962 = ec_public.public_bytes(
        encoding=serialization.Encoding.X962,
        format=serialization.PublicFormat.UncompressedPoint,
    )

    oaep_ciphertext = rsa_oaep_encrypt(rsa_public, key_material)
    pss_signature = rsa_pss_sign(rsa_private, sample_msg)
    ecdsa_signature = ecdsa_p256_sign(ec_private, sample_msg)

    peer_public = ec.generate_private_key(ec_private.curve).public_key()
    shared_secret, derived_key = ecdh_derive_key(ec_private, peer_public)

    return {
        "rsa_public_der_bytes": len(rsa_der),
        "rsa_public_pem_bytes": len(rsa_pem),
        "ec_public_der_bytes": len(ec_der),
        "ec_public_pem_bytes": len(ec_pem),
        "ec_public_x962_bytes": len(ec_x962),
        "sample_key_bytes": len(key_material),
        "rsa_oaep_ciphertext_bytes": len(oaep_ciphertext),
        "rsa_pss_signature_bytes": len(pss_signature),
        "ecdsa_der_signature_bytes": len(ecdsa_signature),
        "ecdh_shared_secret_bytes": len(shared_secret),
        "hkdf_derived_key_bytes": len(derived_key),
    }


def load_ec_public_from_x962(
    data: bytes,
    curve: ec.EllipticCurve = ec.SECP256R1(),
) -> ec.EllipticCurvePublicKey:
    """Carga un punto público ECC codificado según ANSI X9.62.

    Lanza ``ValueError`` ante puntos vacíos, prefijos no soportados, longitud
    incorrecta o coordenadas que no pertenecen a la curva (rechazo controlado).
    """
    _ensure_bytes(data, "data")
    _ensure_instance(curve, ec.EllipticCurve, "curve")
    return ec.EllipticCurvePublicKey.from_encoded_point(curve, data)
