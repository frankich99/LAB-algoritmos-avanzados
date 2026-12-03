"""Biblioteca educativa validada para RSA y curvas elípticas sobre F_p (Guía 10, UNSAAC).

ADVERTENCIA DE SEGURIDAD (USO EXCLUSIVAMENTE EDUCATIVO):
Todas las primitivas implementadas manualmente en este módulo (RSA con primos
pequeños, exponenciación binaria sin tiempo constante, aritmética de Weierstrass
sobre campos finitos pequeños, simulación ECDH y ECDSA didáctico) tienen fines
exclusivamente académicos y de trazabilidad algebraica. Carecen de protección
contra ataques por canales laterales y usan parámetros inseguros; NUNCA deben
emplearse en producción ni para proteger datos reales. Para aplicaciones reales,
utilice únicamente bibliotecas auditadas como ``cryptography`` (véase
``modern_crypto.py``).

Convenciones de la Sección 5 de la Guía 10:
- El punto al infinito O se representa exclusivamente por ``None``.
- Los puntos ordinarios son tuplas ``(x, y)`` normalizadas en ``{0, ..., p - 1}``.
- Todas las funciones validan tipos y precondiciones, rechazando entradas
  inválidas de forma explícita.
"""

from __future__ import annotations

from math import gcd, isqrt, lcm
from random import Random

Point = tuple[int, int] | None

__all__ = [
    "Point",
    "is_prime",
    "egcd",
    "inverse_mod",
    "generate_rsa_keypair",
    "modexp_with_stats",
    "rsa_encrypt_int",
    "rsa_decrypt_int",
    "rsa_decrypt_crt",
    "rsa_decrypt_crt_with_stats",
    "validate_curve",
    "is_on_curve",
    "point_neg",
    "point_add",
    "scalar_mult",
    "scalar_mult_repeated",
    "scalar_mult_with_stats",
    "point_order",
    "enumerate_curve_points",
    "check_curve_group_properties",
    "edu_ecdh_exchange",
    "edu_ecdsa_sign",
    "edu_ecdsa_verify",
]

_SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37,
    41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def _ensure_int(value: object, name: str) -> int:
    """Exige un entero exacto (rechazando explícitamente booleanos y flotantes)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} debe ser int, no {type(value).__name__}")
    return value


def _validate_point_shape(point: object, p: int, name: str = "P") -> Point:
    """Valida que el punto sea None (infinito) o una tupla (x, y) normalizada mod p."""
    if point is None:
        return None
    if not isinstance(point, tuple) or len(point) != 2:
        raise TypeError(f"{name} debe ser None o una tupla (x, y)")
    x = _ensure_int(point[0], f"{name}[0]")
    y = _ensure_int(point[1], f"{name}[1]")
    if not (0 <= x < p and 0 <= y < p):
        raise ValueError(f"{name}=({x}, {y}) fuera de rango normalizado 0 <= coord < {p}")
    return (x, y)


def is_prime(n: int) -> bool:
    """Prueba de primalidad determinista (exacta para enteros de hasta 64+ bits)."""
    _ensure_int(n, "n")
    if n < 2:
        return False
    for sp in _SMALL_PRIMES:
        if n == sp:
            return True
        if n % sp == 0:
            return False

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for a in _MR_BASES:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Algoritmo extendido de Euclides: retorna (g, x, y) con g >= 0 y ax + by = g."""
    _ensure_int(a, "a")
    _ensure_int(b, "b")
    old_r, r = abs(a), abs(b)
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    if a < 0:
        old_x = -old_x
    if b < 0:
        old_y = -old_y
    return old_r, old_x, old_y


def inverse_mod(a: int, modulus: int) -> int:
    """Calcula el inverso modular a^(-1) mod modulus usando Euclides extendido."""
    _ensure_int(a, "a")
    _ensure_int(modulus, "modulus")
    if modulus <= 1:
        raise ValueError("modulus debe ser mayor que 1")
    g, x, _ = egcd(a % modulus, modulus)
    if g != 1:
        raise ValueError(f"{a} no tiene inverso módulo {modulus} (gcd={g})")
    return x % modulus


def generate_rsa_keypair(
    p: int,
    q: int,
    e: int,
) -> tuple[tuple[int, int], tuple[int, int, int, int]]:
    """Genera un par de claves RSA educativas ((n, e), (n, d, p, q)) con lambda(n).

    Solo educativo: usa primos pequeños suministrados por el usuario sin padding.
    """
    _ensure_int(p, "p")
    _ensure_int(q, "q")
    _ensure_int(e, "e")
    if p == q:
        raise ValueError("p y q deben ser distintos")
    if not is_prime(p) or not is_prime(q):
        raise ValueError("p y q deben ser números primos")
    if e <= 1:
        raise ValueError("e debe ser mayor que 1")
    n = p * q
    lam = lcm(p - 1, q - 1)
    if gcd(e, lam) != 1:
        raise ValueError("e no es coprimo con lambda(n)")
    d = inverse_mod(e, lam)
    return (n, e), (n, d, p, q)


def modexp_with_stats(base: int, exp: int, modulus: int) -> dict:
    """Exponenciación modular binaria con traza y conteo de multiplicaciones modulares."""
    _ensure_int(base, "base")
    _ensure_int(exp, "exp")
    _ensure_int(modulus, "modulus")
    if modulus <= 1:
        raise ValueError("modulus debe ser mayor que 1")
    if exp < 0:
        raise ValueError("exp debe ser no negativo")

    result = 1 % modulus
    cur = base % modulus
    k = exp
    step = 0
    squarings = 0
    multiplications = 0
    steps: list[dict] = []

    while k > 0:
        bit = k & 1
        before = result
        if bit:
            result = (result * cur) % modulus
            multiplications += 1
        next_cur = (cur * cur) % modulus if (k >> 1) > 0 else cur
        if (k >> 1) > 0:
            squarings += 1
        steps.append({
            "paso": step,
            "bit": bit,
            "potencia_base": cur,
            "acum_antes": before,
            "acum_despues": result,
        })
        cur = next_cur
        k >>= 1
        step += 1

    return {
        "result": result,
        "steps": steps,
        "squarings": squarings,
        "multiplications": multiplications,
        "total_mod_muls": squarings + multiplications,
    }


def _validate_rsa_public_key(public_key: object) -> tuple[int, int]:
    if not isinstance(public_key, tuple) or len(public_key) != 2:
        raise TypeError("public_key debe ser una tupla (n, e)")
    n = _ensure_int(public_key[0], "n")
    e = _ensure_int(public_key[1], "e")
    if n <= 3 or e <= 1:
        raise ValueError("public_key inválida")
    return n, e


def _validate_rsa_private_key(private_key: object) -> tuple[int, int, int, int]:
    if not isinstance(private_key, tuple) or len(private_key) != 4:
        raise TypeError("private_key debe ser una tupla (n, d, p, q)")
    n = _ensure_int(private_key[0], "n")
    d = _ensure_int(private_key[1], "d")
    p = _ensure_int(private_key[2], "p")
    q = _ensure_int(private_key[3], "q")
    if p <= 1 or q <= 1 or p == q or p * q != n or d <= 0:
        raise ValueError("private_key inconsistente o inválida")
    return n, d, p, q


def rsa_encrypt_int(m: int, public_key: tuple[int, int]) -> int:
    """Cifra un entero m (0 <= m < n) con RSA de libro (solo educativo)."""
    n, e = _validate_rsa_public_key(public_key)
    _ensure_int(m, "m")
    if not 0 <= m < n:
        raise ValueError("El mensaje debe cumplir 0 <= m < n")
    return pow(m, e, n)


def rsa_decrypt_int(c: int, private_key: tuple[int, int, int, int]) -> int:
    """Descifra un entero c (0 <= c < n) directamente mediante c^d mod n."""
    n, d, _, _ = _validate_rsa_private_key(private_key)
    _ensure_int(c, "c")
    if not 0 <= c < n:
        raise ValueError("Texto cifrado fuera de rango")
    return pow(c, d, n)


def rsa_decrypt_crt(c: int, private_key: tuple[int, int, int, int]) -> int:
    """Descifra un entero c (0 <= c < n) acelerado mediante TCR y fórmula de Garner."""
    n, d, p, q = _validate_rsa_private_key(private_key)
    _ensure_int(c, "c")
    if not 0 <= c < n:
        raise ValueError("Texto cifrado fuera de rango")
    dp = d % (p - 1)
    dq = d % (q - 1)
    q_inv = inverse_mod(q, p)
    mp = pow(c, dp, p)
    mq = pow(c, dq, q)
    h = (q_inv * (mp - mq)) % p
    return (mq + h * q) % n


def rsa_decrypt_crt_with_stats(c: int, private_key: tuple[int, int, int, int]) -> dict:
    """Descifra mediante TCR registrando multiplicaciones modulares y parámetros CRT."""
    n, d, p, q = _validate_rsa_private_key(private_key)
    _ensure_int(c, "c")
    if not 0 <= c < n:
        raise ValueError("Texto cifrado fuera de rango")
    dp = d % (p - 1)
    dq = d % (q - 1)
    q_inv = inverse_mod(q, p)
    st_p = modexp_with_stats(c % p, dp, p)
    st_q = modexp_with_stats(c % q, dq, q)
    mp = st_p["result"]
    mq = st_q["result"]
    h = (q_inv * (mp - mq)) % p
    m = (mq + h * q) % n
    squarings = st_p["squarings"] + st_q["squarings"]
    # +1 por q_inv*(mp-mq) y +1 por recombinación h*q
    multiplications = st_p["multiplications"] + st_q["multiplications"] + 2
    return {
        "result": m,
        "dp": dp,
        "dq": dq,
        "q_inv": q_inv,
        "mp": mp,
        "mq": mq,
        "squarings": squarings,
        "multiplications": multiplications,
        "total_mod_muls": squarings + multiplications,
    }


def validate_curve(a: int, b: int, p: int) -> None:
    """Valida primo p >= 5 y condición de no singularidad 4a^3 + 27b^2 != 0 (mod p)."""
    _ensure_int(a, "a")
    _ensure_int(b, "b")
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5 sobre F_p")
    discriminant = (4 * (a % p) ** 3 + 27 * (b % p) ** 2) % p
    if discriminant == 0:
        raise ValueError(
            f"Curva singular: 4a^3 + 27b^2 == 0 (mod {p}) para a={a}, b={b}"
        )


def is_on_curve(P: Point, a: int, b: int, p: int) -> bool:
    """Verifica si P pertenece a E: y^2 = x^3 + ax + b (mod p) o es O (None)."""
    validate_curve(a, b, p)
    if P is None:
        return True
    if not isinstance(P, tuple) or len(P) != 2:
        raise TypeError("P debe ser None o una tupla (x, y)")
    x = _ensure_int(P[0], "P[0]")
    y = _ensure_int(P[1], "P[1]")
    if not (0 <= x < p and 0 <= y < p):
        return False
    return (y * y - (x * x * x + a * x + b)) % p == 0


def point_neg(P: Point, p: int) -> Point:
    """Calcula el inverso aditivo -P = (x, -y mod p); -O = O."""
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5")
    checked = _validate_point_shape(P, p, "P")
    if checked is None:
        return None
    x, y = checked
    return x, (-y) % p


def point_add(
    P: Point,
    Q: Point,
    a: int,
    p: int,
    b: int | None = None,
) -> Point:
    """Suma o duplica puntos en la curva elíptica E(F_p) usando forma de Weierstrass."""
    _ensure_int(a, "a")
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5")
    if b is not None:
        validate_curve(a, b, p)
        if not is_on_curve(P, a, b, p):
            raise ValueError(f"El punto P={P} no pertenece a la curva")
        if not is_on_curve(Q, a, b, p):
            raise ValueError(f"El punto Q={Q} no pertenece a la curva")
    else:
        _validate_point_shape(P, p, "P")
        _validate_point_shape(Q, p, "Q")

    if P is None:
        return Q
    if Q is None:
        return P

    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None

    if P == Q:
        if y1 % p == 0:
            return None
        slope = ((3 * x1 * x1 + a) * inverse_mod(2 * y1, p)) % p
    else:
        slope = ((y2 - y1) * inverse_mod((x2 - x1) % p, p)) % p

    x3 = (slope * slope - x1 - x2) % p
    y3 = (slope * (x1 - x3) - y1) % p
    return x3, y3


def scalar_mult(
    k: int,
    P: Point,
    a: int,
    p: int,
    b: int | None = None,
) -> Point:
    """Multiplicación escalar kP mediante doble y suma en O(log |k|) operaciones."""
    _ensure_int(k, "k")
    _ensure_int(a, "a")
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5")
    if b is not None:
        validate_curve(a, b, p)
        if not is_on_curve(P, a, b, p):
            raise ValueError(f"El punto P={P} no pertenece a la curva")
    else:
        _validate_point_shape(P, p, "P")

    if k == 0 or P is None:
        return None
    if k < 0:
        return scalar_mult(-k, point_neg(P, p), a, p, b=b)

    result: Point = None
    addend: Point = P
    scalar = k
    while scalar:
        if scalar & 1:
            result = point_add(result, addend, a, p, b=b)
        scalar >>= 1
        if scalar:
            addend = point_add(addend, addend, a, p, b=b)
    return result


def scalar_mult_repeated(
    k: int,
    P: Point,
    a: int,
    p: int,
    b: int | None = None,
) -> Point:
    """Calcula kP mediante suma repetida O(|k|) para contrastar con doble y suma."""
    _ensure_int(k, "k")
    if b is not None:
        validate_curve(a, b, p)
        if not is_on_curve(P, a, b, p):
            raise ValueError(f"El punto P={P} no pertenece a la curva")
    else:
        _validate_point_shape(P, p, "P")

    if k == 0 or P is None:
        return None
    base = point_neg(P, p) if k < 0 else P
    result: Point = None
    for _ in range(abs(k)):
        result = point_add(result, base, a, p, b=b)
    return result


def scalar_mult_with_stats(
    k: int,
    P: Point,
    a: int,
    p: int,
    b: int | None = None,
) -> dict:
    """Multiplicación escalar doble y suma con traza detallada paso a paso."""
    _ensure_int(k, "k")
    _ensure_int(a, "a")
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5")
    if b is not None:
        validate_curve(a, b, p)
        if not is_on_curve(P, a, b, p):
            raise ValueError(f"El punto P={P} no pertenece a la curva")
    else:
        _validate_point_shape(P, p, "P")

    if k == 0 or P is None:
        return {
            "result": None,
            "point": None,
            "k": k,
            "binary": "0",
            "doublings": 0,
            "additions": 0,
            "total_ops": 0,
            "steps": [],
            "trace": [],
        }

    base = point_neg(P, p) if k < 0 else P
    bits = bin(abs(k))[2:]
    result: Point = base
    doublings = 0
    additions = 0
    mult = 1
    paso = 1
    steps: list[dict] = [
        {
            "paso": paso,
            "bit": 1,
            "accion": "inicializar",
            "punto_antes": None,
            "punto_despues": result,
            "multiplicidad": mult,
        }
    ]

    for ch in bits[1:]:
        bit_val = int(ch)
        prev = result
        result = point_add(result, result, a, p, b=b)
        doublings += 1
        paso += 1
        mult *= 2
        steps.append({
            "paso": paso,
            "bit": bit_val,
            "accion": "doble",
            "punto_antes": prev,
            "punto_despues": result,
            "multiplicidad": mult,
        })
        if bit_val == 1:
            prev = result
            result = point_add(result, base, a, p, b=b)
            additions += 1
            paso += 1
            mult += 1
            steps.append({
                "paso": paso,
                "bit": bit_val,
                "accion": "suma",
                "punto_antes": prev,
                "punto_despues": result,
                "multiplicidad": mult,
            })

    return {
        "result": result,
        "point": result,
        "k": k,
        "binary": bin(abs(k))[2:],
        "doublings": doublings,
        "additions": additions,
        "total_ops": doublings + additions,
        "steps": steps,
        "trace": steps,
    }


def point_order(
    P: Point,
    a: int,
    p: int,
    limit: int | None = None,
    b: int | None = None,
) -> int:
    """Calcula el orden aditivo r >= 1 de P en E(F_p) tal que rP = O."""
    _ensure_int(a, "a")
    _ensure_int(p, "p")
    if p < 5 or not is_prime(p):
        raise ValueError(f"p={p} debe ser un primo >= 5")
    if b is not None:
        validate_curve(a, b, p)
        if not is_on_curve(P, a, b, p):
            raise ValueError(f"El punto P={P} no pertenece a la curva")
    else:
        _validate_point_shape(P, p, "P")

    if limit is not None:
        _ensure_int(limit, "limit")
        if limit < 1:
            raise ValueError("limit debe ser >= 1")
    max_steps = (p + 1 + 2 * isqrt(p) + 1) if limit is None else limit

    if P is None:
        return 1

    current: Point = P
    order = 1
    while current is not None:
        if order >= max_steps:
            raise ValueError(
                f"El orden de {P} supera el límite especificado ({max_steps})"
            )
        current = point_add(current, P, a, p, b=b)
        order += 1
    return order


def enumerate_curve_points(a: int, b: int, p: int) -> list[Point]:
    """Enumera todos los puntos de la curva educativa E(F_p) incluyendo O (None)."""
    validate_curve(a, b, p)
    residues: dict[int, list[int]] = {}
    for y in range(p):
        residues.setdefault((y * y) % p, []).append(y)
    points: list[Point] = [None]
    for x in range(p):
        rhs = (x * x * x + a * x + b) % p
        for y in residues.get(rhs, ()):
            points.append((x, y))
    return points


def check_curve_group_properties(a: int, b: int, p: int) -> dict:
    """Verifica leyes del grupo abeliano sobre todos los puntos de una curva pequeña."""
    points = enumerate_curve_points(a, b, p)
    pts_set = set(points)

    identity_ok = all(
        point_add(pt, None, a, p, b=b) == pt and point_add(None, pt, a, p, b=b) == pt
        for pt in points
    )
    inverses_ok = all(
        point_add(pt, point_neg(pt, p), a, p, b=b) is None
        and point_add(point_neg(pt, p), pt, a, p, b=b) is None
        for pt in points
    )

    closure_ok = True
    commutativity_ok = True
    for i, p1 in enumerate(points):
        for p2 in points[i:]:
            s12 = point_add(p1, p2, a, p, b=b)
            s21 = point_add(p2, p1, a, p, b=b)
            if s12 not in pts_set or s21 not in pts_set:
                closure_ok = False
            if s12 != s21:
                commutativity_ok = False

    associativity_ok = True
    if len(points) <= 35:
        for p1 in points:
            for p2 in points:
                s12 = point_add(p1, p2, a, p, b=b)
                for p3 in points:
                    lhs = point_add(s12, p3, a, p, b=b)
                    rhs = point_add(p1, point_add(p2, p3, a, p, b=b), a, p, b=b)
                    if lhs != rhs:
                        associativity_ok = False
                        break
                if not associativity_ok:
                    break
            if not associativity_ok:
                break
        assoc_mode = "exhaustiva"
    else:
        rng = Random(202610)
        for _ in range(1500):
            p1, p2, p3 = rng.choice(points), rng.choice(points), rng.choice(points)
            lhs = point_add(point_add(p1, p2, a, p, b=b), p3, a, p, b=b)
            rhs = point_add(p1, point_add(p2, p3, a, p, b=b), a, p, b=b)
            if lhs != rhs:
                associativity_ok = False
                break
        assoc_mode = "muestra_1500"

    return {
        "total_points": len(points),
        "identity_ok": identity_ok,
        "inverses_ok": inverses_ok,
        "closure_ok": closure_ok,
        "commutativity_ok": commutativity_ok,
        "associativity_ok": associativity_ok,
        "associativity_mode": assoc_mode,
        "all_ok": (
            identity_ok
            and inverses_ok
            and closure_ok
            and commutativity_ok
            and associativity_ok
        ),
    }


def edu_ecdh_exchange(
    a: int,
    b: int,
    p: int,
    G: tuple[int, int],
    d_a: int,
    d_b: int,
) -> dict:
    """Simulación educativa de acuerdo ECDH sobre curva pequeña (NO usar en producción)."""
    validate_curve(a, b, p)
    if G is None or not is_on_curve(G, a, b, p):
        raise ValueError("G debe ser un punto ordinario perteneciente a la curva")
    _ensure_int(d_a, "d_a")
    _ensure_int(d_b, "d_b")
    if d_a <= 0 or d_b <= 0:
        raise ValueError("Los escalares secretos deben ser positivos")

    q_a = scalar_mult(d_a, G, a, p, b=b)
    q_b = scalar_mult(d_b, G, a, p, b=b)
    shared_a = scalar_mult(d_a, q_b, a, p, b=b)
    shared_b = scalar_mult(d_b, q_a, a, p, b=b)
    return {
        "Q_a": q_a,
        "Q_b": q_b,
        "shared_a": shared_a,
        "shared_b": shared_b,
        "match": shared_a == shared_b,
    }


def edu_ecdsa_sign(
    z: int,
    d: int,
    G: tuple[int, int],
    a: int,
    b: int,
    p: int,
    n: int,
    k: int,
) -> tuple[int, int]:
    """Firma ECDSA educativa con nonce explícito k (SOLO demostración académica)."""
    validate_curve(a, b, p)
    if G is None or not is_on_curve(G, a, b, p):
        raise ValueError("G debe ser un punto válido en la curva")
    _ensure_int(z, "z")
    _ensure_int(d, "d")
    _ensure_int(n, "n")
    _ensure_int(k, "k")
    if not is_prime(n) or n < 3:
        raise ValueError("El orden n del subgrupo debe ser primo >= 3")
    if point_order(G, a, p, limit=n + 1, b=b) != n:
        raise ValueError(f"G={G} no tiene orden n={n}")
    if not (1 <= d < n):
        raise ValueError("La clave privada d debe cumplir 1 <= d < n")
    if not (1 <= k < n):
        raise ValueError("El nonce k debe cumplir 1 <= k < n")

    r_point = scalar_mult(k, G, a, p, b=b)
    if r_point is None:
        raise ValueError("kG resultó en el punto al infinito")
    r = r_point[0] % n
    if r == 0:
        raise ValueError("r == 0; elija otro nonce k")
    s = (inverse_mod(k, n) * (z + r * d)) % n
    if s == 0:
        raise ValueError("s == 0; elija otro nonce k")
    return r, s


def edu_ecdsa_verify(
    z: int,
    signature: tuple[int, int],
    Q: Point,
    G: tuple[int, int],
    a: int,
    b: int,
    p: int,
    n: int,
) -> bool:
    """Verificación ECDSA educativa (SOLO demostración académica)."""
    validate_curve(a, b, p)
    if G is None or not is_on_curve(G, a, b, p):
        raise ValueError("G debe pertenecer a la curva")
    if Q is None or not is_on_curve(Q, a, b, p):
        raise ValueError("La clave pública Q debe ser un punto ordinario en la curva")
    _ensure_int(z, "z")
    _ensure_int(n, "n")
    if not isinstance(signature, tuple) or len(signature) != 2:
        raise TypeError("signature debe ser una tupla (r, s)")
    r = _ensure_int(signature[0], "r")
    s = _ensure_int(signature[1], "s")
    if not (1 <= r < n and 1 <= s < n):
        return False

    w = inverse_mod(s, n)
    u1 = (z * w) % n
    u2 = (r * w) % n
    pt = point_add(
        scalar_mult(u1, G, a, p, b=b),
        scalar_mult(u2, Q, a, p, b=b),
        a,
        p,
        b=b,
    )
    if pt is None:
        return False
    return (pt[0] % n) == r
