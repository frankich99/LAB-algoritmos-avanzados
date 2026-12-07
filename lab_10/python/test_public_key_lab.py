"""Suite de pruebas automatizadas para la Guía 10 (RSA y curvas elípticas)."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import math
from random import Random
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from cli import main as cli_main
from modern_crypto import (
    ecdh_derive_key,
    ecdsa_p256_sign,
    ecdsa_p256_verify,
    generate_p256_keypair,
    generate_rsa2048_keypair,
    load_ec_public_from_x962,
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
    egcd,
    enumerate_curve_points,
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
    scalar_mult_repeated,
    scalar_mult_with_stats,
)


def _tamper_bytes(data: bytes) -> bytes:
    """Invierte el bit menos significativo del último byte de ``data``."""
    if not data:
        return b"\x01"
    return data[:-1] + bytes([data[-1] ^ 0x01])


class TestPropiedadesRSA(unittest.TestCase):
    def test_egcd_y_inverse_mod(self):
        cases = (
            (48, 18, 6),
            (-48, 18, 6),
            (18, -48, 6),
            (0, 17, 17),
            (17, 0, 17),
            (0, 0, 0),
            (7, 80, 1),
        )
        for a, b, expected_g in cases:
            with self.subTest(a=a, b=b):
                g, x, y = egcd(a, b)
                self.assertEqual(g, expected_g)
                self.assertEqual(g, math.gcd(a, b))
                self.assertEqual(a * x + b * y, g)

        for a, modulus, expected_inv in ((7, 80, 23), (17, 11, 2), (-3, 17, 11)):
            with self.subTest(a=a, modulus=modulus):
                inv = inverse_mod(a, modulus)
                self.assertEqual(inv, expected_inv)
                self.assertTrue(0 <= inv < modulus)
                self.assertEqual((a * inv) % modulus, 1)

        for a, modulus in ((0, 17), (4, 80), (6, 9), (1, 1), (1, 0), (1, -5)):
            with self.subTest(invalido=(a, modulus)):
                with self.assertRaises(ValueError):
                    inverse_mod(a, modulus)

    def test_01_rechaza_p_igual_q_compuestos_y_bool(self):
        # Caso mínimo 1 y Propiedad 1: p == q rechazado.
        for p, q, e in ((11, 11, 7), (17, 17, 3), (101, 101, 65537)):
            with self.subTest(p_igual_q=(p, q, e)):
                with self.assertRaises(ValueError):
                    generate_rsa_keypair(p, q, e)

        # Primos compuestos, menores que 2 y negativos rechazados.
        for p, q, e in (
            (4, 17, 3),
            (11, 15, 7),
            (9, 21, 5),
            (1, 17, 3),
            (0, 17, 3),
            (-11, 17, 7),
            (341, 17, 7),
            (561, 17, 7),
        ):
            with self.subTest(no_primo=(p, q, e)):
                with self.assertRaises(ValueError):
                    generate_rsa_keypair(p, q, e)

        # Booleanos y tipos no enteros rechazados con TypeError.
        invalid_type_calls = (
            lambda: generate_rsa_keypair(True, 17, 7),  # type: ignore[arg-type]
            lambda: generate_rsa_keypair(11, False, 7),  # type: ignore[arg-type]
            lambda: generate_rsa_keypair(11, 17, True),  # type: ignore[arg-type]
            lambda: generate_rsa_keypair(11.0, 17, 7),  # type: ignore[arg-type]
            lambda: egcd(True, 5),  # type: ignore[arg-type]
            lambda: inverse_mod(3, True),  # type: ignore[arg-type]
            lambda: rsa_encrypt_int(True, (187, 7)),  # type: ignore[arg-type]
            lambda: rsa_decrypt_int(False, (187, 23, 11, 17)),  # type: ignore[arg-type]
            lambda: rsa_decrypt_crt(True, (187, 23, 11, 17)),  # type: ignore[arg-type]
        )
        for idx, fn in enumerate(invalid_type_calls):
            with self.subTest(tipo_invalido=idx):
                with self.assertRaises(TypeError):
                    fn()

    def test_02_e_no_coprimo_y_relacion_ed_carmichael(self):
        # Caso mínimo 2 y Propiedad 2: e no coprimo con lambda(187) = 80 rechazado.
        for bad_e in (0, 1, -7, 2, 4, 5, 10, 16, 40, 80):
            with self.subTest(bad_e=bad_e):
                with self.assertRaises(ValueError):
                    generate_rsa_keypair(11, 17, bad_e)

        # Verificación de claves válidas y e*d ≡ 1 (mod lcm(p - 1, q - 1)).
        key_configs = (
            (11, 17, 7, 187, 23),
            (13, 19, 5, 247, None),
            (23, 29, 3, 667, None),
            (61, 53, 17, 3233, None),
            (101, 103, 65537, 10403, None),
        )
        for p, q, e, expected_n, expected_d in key_configs:
            with self.subTest(p=p, q=q, e=e):
                pub, priv = generate_rsa_keypair(p, q, e)
                self.assertEqual(pub, (expected_n, e))
                self.assertEqual(priv[0], expected_n)
                self.assertEqual(priv[2:], (p, q))
                d = priv[1]
                if expected_d is not None:
                    self.assertEqual(d, expected_d)
                lam = math.lcm(p - 1, q - 1)
                self.assertEqual(math.gcd(e, lam), 1)
                self.assertEqual((e * d) % lam, 1)

    def test_03_bordes_de_mensaje_y_rechazo_fuera_de_rango(self):
        # Caso mínimo 3: mensajes 0, 1, n - 1 válidos; negativos y >= n rechazados.
        pub, priv = generate_rsa_keypair(11, 17, 7)
        n = pub[0]
        self.assertEqual(n, 187)
        self.assertEqual(rsa_encrypt_int(42, pub), 15)

        for m in (0, 1, 42, n - 2, n - 1):
            with self.subTest(mensaje_valido=m):
                c = rsa_encrypt_int(m, pub)
                self.assertTrue(0 <= c < n)
                self.assertEqual(rsa_decrypt_int(c, priv), m)
                self.assertEqual(rsa_decrypt_crt(c, priv), m)

        for bad_val in (-100, -1, n, n + 1, n + 500):
            with self.subTest(fuera_de_rango=bad_val):
                with self.assertRaises(ValueError):
                    rsa_encrypt_int(bad_val, pub)
                with self.assertRaises(ValueError):
                    rsa_decrypt_int(bad_val, priv)
                with self.assertRaises(ValueError):
                    rsa_decrypt_crt(bad_val, priv)

    def test_04_comparacion_exhaustiva_directo_y_crt(self):
        # Caso mínimo 4 y Propiedades 3 y 4: todos los m en range(187).
        for p, q, e in ((11, 17, 7), (13, 19, 5)):
            pub, priv = generate_rsa_keypair(p, q, e)
            n = pub[0]
            for m in range(n):
                with self.subTest(n=n, m=m):
                    c = rsa_encrypt_int(m, pub)
                    m_direct = rsa_decrypt_int(c, priv)
                    m_crt = rsa_decrypt_crt(c, priv)
                    self.assertEqual(m_direct, m)
                    self.assertEqual(m_crt, m)
                    self.assertEqual(m_crt, m_direct)

        # Verificación adicional sobre parámetros ligeramente mayores con semilla fija.
        pub_big, priv_big = generate_rsa_keypair(1009, 1013, 65537)
        rng = Random(202610)
        for _ in range(40):
            m = rng.randrange(pub_big[0])
            with self.subTest(n=pub_big[0], m=m):
                c = rsa_encrypt_int(m, pub_big)
                m_direct = rsa_decrypt_int(c, priv_big)
                m_crt = rsa_decrypt_crt(c, priv_big)
                self.assertEqual(m_direct, m)
                self.assertEqual(m_crt, m)


class TestCurvasElipticasYGrupo(unittest.TestCase):
    def test_05_punto_al_infinito(self):
        # Caso mínimo 5: representación de O mediante None.
        for a, b, p in ((2, 2, 17), (2, 3, 97)):
            with self.subTest(a=a, b=b, p=p):
                self.assertTrue(is_on_curve(None, a, b, p))
                self.assertIsNone(point_neg(None, p))
                self.assertIsNone(point_add(None, None, a, p, b=b))
                self.assertEqual(point_order(None, a, p, b=b), 1)
                for k in (-5, 0, 1, 7):
                    self.assertIsNone(scalar_mult(k, None, a, p, b=b))

    def test_06_curvas_singulares_y_puntos_fuera_de_curva(self):
        # Caso mínimo 6 y Propiedad 5: curvas singulares rechazadas (4a^3 + 27b^2 ≡ 0 mod p).
        singular_curves = (
            (0, 0, 17),
            (14, 2, 17),  # -3 = 14 mod 17, 4*(-27) + 27*4 = 0 mod 17
            (0, 0, 97),
            (94, 2, 97),  # -3 = 94 mod 97
        )
        for a, b, p in singular_curves:
            with self.subTest(curva_singular=(a, b, p)):
                self.assertEqual((4 * pow(a, 3, p) + 27 * pow(b, 2, p)) % p, 0)
                with self.assertRaises(ValueError):
                    is_on_curve(None, a, b, p)
                with self.assertRaises(ValueError):
                    enumerate_curve_points(a, b, p)
                with self.assertRaises(ValueError):
                    check_curve_group_properties(a, b, p)
                with self.assertRaises(ValueError):
                    edu_ecdh_exchange(a, b, p, (0, 0), 1, 2)
                with self.assertRaises(ValueError):
                    edu_ecdsa_sign(4, 3, (0, 0), a, b, p, 5, 4)

        for bad_p in (1, 2, 3, 4, 9, 15):
            with self.subTest(primo_invalido=bad_p):
                with self.assertRaises(ValueError):
                    is_on_curve(None, 2, 2, bad_p)

        # Puntos fuera de la curva E(F_17): y^2 = x^3 + 2x + 2 y coordenadas no normalizadas.
        a, b, p = 2, 2, 17
        valid_p = (5, 1)
        off_curve_points = ((5, 2), (0, 0), (1, 1), (17, 1), (-1, 1), (5, 18))
        for bad_pt in off_curve_points:
            with self.subTest(punto_invalido=bad_pt):
                self.assertFalse(is_on_curve(bad_pt, a, b, p))
                with self.assertRaises(ValueError):
                    point_add(bad_pt, valid_p, a, p, b=b)
                with self.assertRaises(ValueError):
                    point_add(valid_p, bad_pt, a, p, b=b)
                with self.assertRaises(ValueError):
                    scalar_mult(3, bad_pt, a, p, b=b)
                with self.assertRaises(ValueError):
                    scalar_mult_repeated(3, bad_pt, a, p, b=b)
                with self.assertRaises(ValueError):
                    scalar_mult_with_stats(3, bad_pt, a, p, b=b)
                with self.assertRaises(ValueError):
                    point_order(bad_pt, a, p, b=b)
                with self.assertRaises(ValueError):
                    edu_ecdh_exchange(a, b, p, bad_pt, 2, 3)

        for unnormalized in ((17, 1), (-1, 1), (5, 17)):
            with self.subTest(no_normalizado=unnormalized):
                with self.assertRaises(ValueError):
                    point_neg(unnormalized, p)

        with self.assertRaises(ValueError):
            edu_ecdsa_sign(4, 3, (3, 7), 2, 3, 97, 5, 4)
        with self.assertRaises(ValueError):
            edu_ecdsa_verify(4, (3, 2), (80, 87), (3, 7), 2, 3, 97, 5)
        with self.assertRaises(ValueError):
            edu_ecdsa_verify(4, (3, 2), (80, 86), (3, 6), 2, 3, 97, 5)
        with self.assertRaises(ValueError):
            edu_ecdsa_verify(4, (3, 2), None, (3, 6), 2, 3, 97, 5)

        for bad_type_call in (
            lambda: is_on_curve([5, 1], a, b, p),  # type: ignore[arg-type]
            lambda: is_on_curve((True, 1), a, b, p),  # type: ignore[arg-type]
            lambda: scalar_mult(True, valid_p, a, p, b=b),  # type: ignore[arg-type]
        ):
            with self.assertRaises(TypeError):
                bad_type_call()

    def test_07_operaciones_basicas_f17(self):
        # Caso mínimo 7 y Propiedad 6: P + O, P + (-P), 2P, 3P y 0P en E(F_17).
        a, b, p = 2, 2, 17
        pt_p = (5, 1)
        self.assertTrue(is_on_curve(pt_p, a, b, p))
        self.assertEqual(point_add(pt_p, None, a, p, b=b), pt_p)
        self.assertEqual(point_add(None, pt_p, a, p, b=b), pt_p)

        neg_p = point_neg(pt_p, p)
        self.assertEqual(neg_p, (5, 16))
        self.assertTrue(is_on_curve(neg_p, a, b, p))
        self.assertIsNone(point_add(pt_p, neg_p, a, p, b=b))

        p2 = point_add(pt_p, pt_p, a, p, b=b)
        self.assertEqual(p2, (6, 3))
        self.assertEqual(scalar_mult(2, pt_p, a, p, b=b), (6, 3))

        p3 = scalar_mult(3, pt_p, a, p, b=b)
        self.assertEqual(p3, (10, 6))
        self.assertEqual(point_add(p2, pt_p, a, p, b=b), (10, 6))
        self.assertEqual(point_add(pt_p, p2, a, p, b=b), (10, 6))

        self.assertIsNone(scalar_mult(0, pt_p, a, p, b=b))

        # Duplicación de un punto de orden 2 con tangente vertical (y == 0).
        self.assertTrue(is_on_curve((0, 0), 1, 0, 17))
        self.assertIsNone(point_add((0, 0), (0, 0), 1, 17, b=0))
        self.assertEqual(point_order((0, 0), 1, 17, b=0), 2)

    def test_08_escalares_negativos_orden_y_doble_y_suma_vs_repetida(self):
        # Caso mínimo 8 y Propiedades 7 y 8: negativos, > orden y comparación con suma repetida.
        a, b, p = 2, 2, 17
        pt_p = (5, 1)
        order = point_order(pt_p, a, p, b=b)
        self.assertEqual(order, 19)

        self.assertEqual(scalar_mult(-1, pt_p, a, p, b=b), point_neg(pt_p, p))
        self.assertEqual(scalar_mult(-3, pt_p, a, p, b=b), point_neg((10, 6), p))
        self.assertEqual(scalar_mult(-3, pt_p, a, p, b=b), (10, 11))
        self.assertIsNone(scalar_mult(order, pt_p, a, p, b=b))
        self.assertEqual(
            scalar_mult(order + 2, pt_p, a, p, b=b),
            scalar_mult(2, pt_p, a, p, b=b),
        )
        self.assertEqual(
            scalar_mult(-order - 3, pt_p, a, p, b=b),
            scalar_mult(-3, pt_p, a, p, b=b),
        )

        for k in range(-25, 26):
            with self.subTest(curva="F_17", k=k):
                fast = scalar_mult(k, pt_p, a, p, b=b)
                slow = scalar_mult_repeated(k, pt_p, a, p, b=b)
                self.assertEqual(fast, slow)
                self.assertTrue(is_on_curve(fast, a, b, p))

        # Traza y conteo de 13P (13 = 1101_2 -> 3 duplicaciones y 2 sumas).
        stats_13 = scalar_mult_with_stats(13, pt_p, a, p, b=b)
        self.assertEqual(stats_13["result"], scalar_mult(13, pt_p, a, p, b=b))
        self.assertEqual(stats_13["doublings"], 3)
        self.assertEqual(stats_13["additions"], 2)
        self.assertEqual(stats_13["total_ops"], 5)
        self.assertGreater(len(stats_13["steps"]), 0)

        for k in (0, 1, 2, 3, 13, 19, -5):
            with self.subTest(stats_k=k):
                st = scalar_mult_with_stats(k, pt_p, a, p, b=b)
                self.assertEqual(st["result"], scalar_mult(k, pt_p, a, p, b=b))

    def test_09_grupo_clausura_f17_f97_y_ecdsa_diapositivas(self):
        # Caso mínimo 9 y Propiedades 6, 8, 9 y 10 en curvas pequeñas.
        pts_17 = enumerate_curve_points(2, 2, 17)
        self.assertEqual(pts_17[0], None)
        self.assertEqual(len(pts_17), 19)
        self.assertEqual(len(set(pts_17)), 19)
        self.assertTrue(all(is_on_curve(pt, 2, 2, 17) for pt in pts_17))

        grp_17 = check_curve_group_properties(2, 2, 17)
        for prop in (
            "closure_ok",
            "identity_ok",
            "inverses_ok",
            "commutativity_ok",
            "associativity_ok",
            "all_ok",
        ):
            with self.subTest(curva="F_17", propiedad=prop):
                self.assertTrue(grp_17[prop])
        self.assertEqual(grp_17["total_points"], 19)
        self.assertEqual(grp_17["associativity_mode"], "exhaustiva")

        pts_97 = enumerate_curve_points(2, 3, 97)
        self.assertEqual(pts_97[0], None)
        self.assertEqual(len(pts_97) % 5, 0)
        self.assertTrue(all(is_on_curve(pt, 2, 3, 97) for pt in pts_97))

        grp_97 = check_curve_group_properties(2, 3, 97)
        for prop in (
            "closure_ok",
            "identity_ok",
            "inverses_ok",
            "commutativity_ok",
            "associativity_ok",
            "all_ok",
        ):
            with self.subTest(curva="F_97", propiedad=prop):
                self.assertTrue(grp_97[prop])
        self.assertEqual(grp_97["total_points"], len(pts_97))
        self.assertEqual(grp_97["associativity_mode"], "muestra_1500")

        # Verificación del orden 5 de G=(3, 6) sobre E(F_97): y^2 = x^3 + 2x + 3.
        g_point = (3, 6)
        self.assertTrue(is_on_curve(g_point, 2, 3, 97))
        self.assertEqual(scalar_mult(2, g_point, 2, 97, b=3), (80, 10))
        self.assertEqual(scalar_mult(3, g_point, 2, 97, b=3), (80, 87))
        self.assertEqual(scalar_mult(4, g_point, 2, 97, b=3), (3, 91))
        self.assertIsNone(scalar_mult(5, g_point, 2, 97, b=3))
        self.assertEqual(point_order(g_point, 2, 97, b=3), 5)

        subgroup = [scalar_mult(m, g_point, 2, 97, b=3) for m in range(5)]
        for p1 in subgroup:
            for p2 in subgroup:
                for p3 in subgroup:
                    self.assertEqual(
                        point_add(point_add(p1, p2, 2, 97, b=3), p3, 2, 97, b=3),
                        point_add(p1, point_add(p2, p3, 2, 97, b=3), 2, 97, b=3),
                    )

        for k in range(-10, 11):
            with self.subTest(curva="F_97", k=k):
                self.assertEqual(
                    scalar_mult(k, g_point, 2, 97, b=3),
                    scalar_mult_repeated(k, g_point, 2, 97, b=3),
                )

        # ECDH educativo en ambas curvas.
        for label, params in (
            ("F_17", (2, 2, 17, (5, 1), 4, 7)),
            ("F_97", (2, 3, 97, g_point, 2, 3)),
        ):
            with self.subTest(ecdh_edu=label):
                a_c, b_c, p_c, gen_c, da_c, db_c = params
                res = edu_ecdh_exchange(a_c, b_c, p_c, gen_c, da_c, db_c)
                self.assertTrue(res["match"])
                self.assertEqual(res["Q_a"], scalar_mult(da_c, gen_c, a_c, p_c, b=b_c))
                self.assertEqual(res["Q_b"], scalar_mult(db_c, gen_c, a_c, p_c, b=b_c))
                self.assertIsNotNone(res["shared_a"])
                self.assertEqual(res["shared_a"], res["shared_b"])
                self.assertTrue(is_on_curve(res["shared_a"], a_c, b_c, p_c))

        # Reproducción exacta del ejemplo ECDSA de diapositivas (p=97, G=(3,6), n=5, d=3, z=4, k=4).
        n, d, z, k = 5, 3, 4, 4
        q_point = scalar_mult(d, g_point, 2, 97, b=3)
        self.assertEqual(q_point, (80, 87))

        sig = edu_ecdsa_sign(z, d, g_point, 2, 3, 97, n, k)
        self.assertEqual(sig, (3, 2))
        self.assertTrue(edu_ecdsa_verify(z, sig, q_point, g_point, 2, 3, 97, n))

        # Alteración de z (evitando colisión modular z=3 en subgrupo n=5 donde x(G)=x(4G)=3).
        for bad_z in (0, 1, 2):
            with self.subTest(bad_z=bad_z):
                self.assertFalse(edu_ecdsa_verify(bad_z, sig, q_point, g_point, 2, 3, 97, n))

        # Alteración de s (evitando n - s = 3) y de r o rango inválido.
        for bad_s in (0, 1, 4, 5):
            with self.subTest(bad_s=bad_s):
                self.assertFalse(
                    edu_ecdsa_verify(z, (sig[0], bad_s), q_point, g_point, 2, 3, 97, n)
                )
        for bad_r in (0, 1, 2, 4, 5):
            with self.subTest(bad_r=bad_r):
                self.assertFalse(
                    edu_ecdsa_verify(z, (bad_r, sig[1]), q_point, g_point, 2, 3, 97, n)
                )


class TestEsquemasModernos(unittest.TestCase):
    rsa_priv = None
    rsa_pub = None

    @classmethod
    def setUpClass(cls) -> None:
        cls.rsa_priv, cls.rsa_pub = generate_rsa2048_keypair()

    def test_rsa_oaep_y_pss_validos(self):
        assert self.rsa_priv is not None and self.rsa_pub is not None
        self.assertEqual(self.rsa_priv.key_size, 2048)

        messages = (
            b"",
            b"Algoritmos Avanzados",
            bytes(range(32)),
        )
        for msg in messages:
            with self.subTest(oaep_len=len(msg)):
                ct1 = rsa_oaep_encrypt(self.rsa_pub, msg)
                ct2 = rsa_oaep_encrypt(self.rsa_pub, msg)
                self.assertEqual(len(ct1), 256)
                self.assertNotEqual(ct1, ct2)
                self.assertEqual(rsa_oaep_decrypt(self.rsa_priv, ct1), msg)
                self.assertEqual(rsa_oaep_decrypt(self.rsa_priv, ct2), msg)

                sig = rsa_pss_sign(self.rsa_priv, msg)
                self.assertEqual(len(sig), 256)
                self.assertTrue(rsa_pss_verify(self.rsa_pub, sig, msg))

    def test_10_acuerdo_ecdh_p256_dos_pares(self):
        # Caso mínimo 10 y Propiedad 9: acuerdo ECDH P-256 con dos pares de claves.
        alice_priv, alice_pub = generate_p256_keypair()
        bob_priv, bob_pub = generate_p256_keypair()
        eve_priv, _ = generate_p256_keypair()

        shared_a, key_a = ecdh_derive_key(alice_priv, bob_pub)
        shared_b, key_b = ecdh_derive_key(bob_priv, alice_pub)
        self.assertEqual(shared_a, shared_b)
        self.assertEqual(len(shared_a), 32)
        self.assertEqual(key_a, key_b)
        self.assertEqual(len(key_a), 32)

        # Distinto contexto info o tercero produce clave distinta.
        _, key_other_info = ecdh_derive_key(alice_priv, bob_pub, info=b"otro-contexto")
        _, key_eve = ecdh_derive_key(eve_priv, bob_pub)
        self.assertNotEqual(key_a, key_other_info)
        self.assertNotEqual(key_a, key_eve)

    def test_11_alteracion_rsa_pss_rsa_oaep_y_ecdsa(self):
        # Caso mínimo 11 y Propiedad 10: alteraciones en RSA-PSS, RSA-OAEP y ECDSA.
        assert self.rsa_priv is not None and self.rsa_pub is not None
        msg = b"UNSAAC-2026-Lab10-Integridad"

        # RSA-PSS
        pss_sig = rsa_pss_sign(self.rsa_priv, msg)
        self.assertTrue(rsa_pss_verify(self.rsa_pub, pss_sig, msg))
        self.assertFalse(rsa_pss_verify(self.rsa_pub, pss_sig, _tamper_bytes(msg)))
        self.assertFalse(rsa_pss_verify(self.rsa_pub, _tamper_bytes(pss_sig), msg))
        self.assertFalse(rsa_pss_verify(self.rsa_pub, pss_sig[:-1], msg))

        # RSA-OAEP
        ct = rsa_oaep_encrypt(self.rsa_pub, msg)
        for pos in (0, len(ct) // 2, len(ct) - 1):
            with self.subTest(oaep_tamper_pos=pos):
                tampered_ct = bytearray(ct)
                tampered_ct[pos] ^= 0x01
                with self.assertRaises(ValueError):
                    rsa_oaep_decrypt(self.rsa_priv, bytes(tampered_ct))
        with self.assertRaises(ValueError):
            rsa_oaep_decrypt(self.rsa_priv, ct[:-1])

        # ECDSA P-256
        ec_priv, ec_pub = generate_p256_keypair()
        _, other_ec_pub = generate_p256_keypair()
        ec_sig = ecdsa_p256_sign(ec_priv, msg)
        self.assertTrue(ecdsa_p256_verify(ec_pub, ec_sig, msg))
        self.assertFalse(ecdsa_p256_verify(ec_pub, ec_sig, _tamper_bytes(msg)))
        self.assertFalse(ecdsa_p256_verify(ec_pub, _tamper_bytes(ec_sig), msg))
        self.assertFalse(ecdsa_p256_verify(ec_pub, ec_sig[:-1], msg))
        self.assertFalse(ecdsa_p256_verify(ec_pub, b"", msg))
        self.assertFalse(ecdsa_p256_verify(other_ec_pub, ec_sig, msg))

    def test_12_entrada_publica_ecc_x962_invalida(self):
        # Caso mínimo 12: carga X9.62 válida y rechazo controlado ante entradas inválidas.
        priv, pub = generate_p256_keypair()
        valid_x962 = pub.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint,
        )
        self.assertEqual(len(valid_x962), 65)
        self.assertEqual(valid_x962[0], 0x04)

        reloaded = load_ec_public_from_x962(valid_x962)
        peer_priv, _ = generate_p256_keypair()
        self.assertEqual(
            ecdh_derive_key(peer_priv, pub),
            ecdh_derive_key(peer_priv, reloaded),
        )
        sig = ecdsa_p256_sign(priv, b"x962-ok")
        self.assertTrue(ecdsa_p256_verify(reloaded, sig, b"x962-ok"))

        # Punto fuera de P-256 manteniendo x válido y alterando el bit menos significativo de y.
        off_curve_y = bytearray(valid_x962)
        off_curve_y[-1] ^= 0x01

        invalid_points = {
            "vacio": b"",
            "truncado_64": valid_x962[:-1],
            "truncado_33": valid_x962[:33],
            "longitud_excesiva": valid_x962 + b"\x00",
            "prefijo_0x05": b"\x05" + valid_x962[1:],
            "prefijo_0x00": b"\x00" + valid_x962[1:],
            "prefijo_0x06": b"\x06" + valid_x962[1:],
            "origen_fuera_de_curva": b"\x04" + b"\x00" * 64,
            "y_alterado_fuera_de_curva": bytes(off_curve_y),
            "coordenadas_mayores_que_p": b"\x04" + b"\xff" * 64,
        }
        for label, bad_x962 in invalid_points.items():
            with self.subTest(caso=label):
                with self.assertRaises(ValueError):
                    load_ec_public_from_x962(bad_x962, ec.SECP256R1())

        with self.assertRaises(TypeError):
            load_ec_public_from_x962("04" + "00" * 64)  # type: ignore[arg-type]


class TestCLI(unittest.TestCase):
    def _run_cli(self, argv: list[str]) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(argv)
        return code, buf.getvalue()

    def test_13_subcomandos_cli_texto_y_json(self):
        # Caso 13: pruebas de cli_main para rsa, ecc, slides-ecdsa, modern-rsa y modern-ecc.
        text_cases = (
            (["rsa"], 0),
            (["ecc"], 0),
            (["slides-ecdsa"], 0),
            (["modern-rsa", "--tamper"], 0),
            (["modern-ecc", "--tamper"], 0),
            (["ecc", "--x", "5", "--y", "2"], 1),
        )
        for argv, expected_code in text_cases:
            with self.subTest(modo="texto", argv=argv):
                code, out = self._run_cli(argv)
                self.assertEqual(code, expected_code)
                self.assertTrue(out.strip())

        json_cases = (
            ("rsa", ["rsa", "--json"]),
            ("ecc", ["ecc", "--json"]),
            ("slides-ecdsa", ["slides-ecdsa", "--json"]),
            ("modern-rsa", ["modern-rsa", "--tamper", "--json"]),
            ("modern-ecc", ["modern-ecc", "--tamper", "--json"]),
        )
        parsed_by_cmd: dict[str, dict] = {}
        for cmd, argv in json_cases:
            with self.subTest(modo="json", argv=argv):
                code, out = self._run_cli(argv)
                self.assertEqual(code, 0)
                data = json.loads(out)
                self.assertIsInstance(data, dict)
                parsed_by_cmd[cmd] = data

        self.assertEqual(parsed_by_cmd["rsa"]["n"], 187)
        self.assertEqual(parsed_by_cmd["rsa"]["d"], 23)
        self.assertEqual(parsed_by_cmd["rsa"]["ciphertext"], 15)
        self.assertTrue(parsed_by_cmd["rsa"]["match"])

        self.assertTrue(parsed_by_cmd["ecc"]["on_curve"])
        self.assertEqual(parsed_by_cmd["ecc"]["order"], 19)
        self.assertTrue(parsed_by_cmd["ecc"]["consistent"])

        self.assertEqual(parsed_by_cmd["slides-ecdsa"]["order_G"], 5)
        self.assertEqual(parsed_by_cmd["slides-ecdsa"]["signature"], {"r": 3, "s": 2})
        self.assertTrue(parsed_by_cmd["slides-ecdsa"]["ok"])

        self.assertTrue(parsed_by_cmd["modern-rsa"]["oaep_roundtrip_ok"])
        self.assertTrue(parsed_by_cmd["modern-rsa"]["pss_valid"])
        self.assertTrue(parsed_by_cmd["modern-rsa"]["tamper"]["all_rejected"])

        self.assertTrue(parsed_by_cmd["modern-ecc"]["ecdh_match"])
        self.assertTrue(parsed_by_cmd["modern-ecc"]["ecdsa_valid"])
        self.assertEqual(parsed_by_cmd["modern-ecc"]["derived_key_bytes"], 32)
        self.assertTrue(parsed_by_cmd["modern-ecc"]["tamper"]["all_rejected"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
