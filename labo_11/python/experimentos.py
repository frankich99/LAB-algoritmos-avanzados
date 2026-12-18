"""Orquestador experimental de Circom 2 y snarkjs (Groth16) con mediciones reproducibles.

Ejecuta:
- Compilación y pruebas de cuadrado.circom (x=3 y x=4)
- Compilación y 5 pruebas de diferentes.circom: (1,0), (0,1), (1,1), (0,0), (2,0)
- Preparación de claves Groth16 con circuitos/pot.ptau
- Generación y verificación válida + 2 verificaciones negativas (public y proof alterados)
- Mediciones de tiempo (>= 5 repeticiones, reportando mediana) con measure_command()
- Registro de tamaños de artefactos, señales, restricciones y versiones del entorno.
"""

from __future__ import annotations

import csv
import json
import platform
import re
import shutil
import statistics
import sys
from pathlib import Path

from ejercicios_resueltos import run_resueltos_python
from zkp_lab import measure_command

ROOT = Path(__file__).resolve().parent.parent
CIRCUITOS_DIR = ROOT / "circuitos"
ENTRADAS_DIR = CIRCUITOS_DIR / "entradas"
SALIDA_DIR = CIRCUITOS_DIR / "salida"
SALIDA_CUADRADO = SALIDA_DIR / "cuadrado"
SALIDA_DIFERENTES = SALIDA_DIR / "diferentes"
RESULTS_DIR = ROOT / "python" / "resultados"
POT_PTAU = CIRCUITOS_DIR / "pot.ptau"

REPETICIONES = 5


def resolve_tools() -> dict[str, list[str]]:
    circom_bin = shutil.which("circom")
    if not circom_bin:
        cargo_circom = Path.home() / ".cargo" / "bin" / "circom.exe"
        if cargo_circom.exists():
            circom_bin = str(cargo_circom)
    if not circom_bin:
        raise FileNotFoundError("No se encontró el binario 'circom' en PATH ni en ~/.cargo/bin.")

    node_bin = shutil.which("node")
    if not node_bin:
        raise FileNotFoundError("No se encontró 'node' en PATH.")

    snarkjs_pkg = ROOT / "node_modules" / "snarkjs" / "package.json"
    if not snarkjs_pkg.exists():
        raise FileNotFoundError("No se encontró snarkjs en node_modules/. Ejecuta 'npm install'.")
    pkg_data = json.loads(snarkjs_pkg.read_text(encoding="utf-8"))
    bin_entry = pkg_data.get("bin", {})
    rel_cli = bin_entry["snarkjs"] if isinstance(bin_entry, dict) else bin_entry
    snarkjs_cli = (snarkjs_pkg.parent / rel_cli).resolve()
    return {
        "circom": [circom_bin],
        "node": [node_bin],
        "snarkjs": [node_bin, str(snarkjs_cli)],
        "snarkjs_version": [str(pkg_data.get("version", "desconocida"))],
    }


def parse_r1cs_info(stdout: str) -> dict[str, object]:
    """Extrae curva, wires, constraints, entradas privadas/públicas y salidas de snarkjs r1cs info."""
    # Eliminar códigos ANSI de color si los hay
    clean = re.sub(r"\x1b\[[0-9;]*m", "", stdout)
    patterns = {
        "curva": r"Curve:\s*(.+)",
        "wires": r"# of Wires:\s*(\d+)",
        "restricciones": r"# of Constraints:\s*(\d+)",
        "entradas_privadas": r"# of Private Inputs:\s*(\d+)",
        "entradas_publicas": r"# of Public Inputs:\s*(\d+)",
        "salidas": r"# of Outputs:\s*(\d+)",
        "etiquetas": r"# of Labels:\s*(\d+)",
    }
    info: dict[str, object] = {"raw": clean.strip()}
    for key, pat in patterns.items():
        m = re.search(pat, clean)
        if m:
            val = m.group(1).strip()
            info[key] = int(val) if key != "curva" else val
    return info


def parse_circom_compile_counts(stdout: str) -> dict[str, int]:
    clean = re.sub(r"\x1b\[[0-9;]*m", "", stdout)
    out: dict[str, int] = {}
    for key, pat in [
        ("non_linear", r"non-linear constraints:\s*(\d+)"),
        ("linear", r"linear constraints:\s*(\d+)"),
        ("public_inputs", r"public inputs:\s*(\d+)"),
        ("private_inputs", r"private inputs:\s*(\d+)"),
        ("public_outputs", r"public outputs:\s*(\d+)"),
        ("wires", r"wires:\s*(\d+)"),
        ("labels", r"labels:\s*(\d+)"),
    ]:
        m = re.search(pat, clean)
        if m:
            out[key] = int(m.group(1))
    return out


def extract_error_summary(stdout: str, stderr: str) -> str:
    combined = (stderr + "\n" + stdout).strip()
    lines = [ln.strip() for ln in combined.splitlines() if ln.strip()]
    assert_lines = [ln for ln in lines if "Assert Failed" in ln or "Error in template" in ln]
    if assert_lines:
        return " | ".join(assert_lines[:2])[:200]
    for ln in lines:
        if "Error:" in ln and "throw new Error" not in ln:
            return ln[:200]
    return lines[0][:200] if lines else "Sin detalle"


def run_all_experiments() -> dict[str, object]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    SALIDA_CUADRADO.mkdir(parents=True, exist_ok=True)
    SALIDA_DIFERENTES.mkdir(parents=True, exist_ok=True)

    python_summary = run_resueltos_python()
    tools = resolve_tools()

    # 0. Versiones del entorno
    circom_ver = measure_command([*tools["circom"], "--version"])["stdout"].strip()
    node_ver = measure_command([*tools["node"], "--version"])["stdout"].strip()
    snarkjs_ver = tools["snarkjs_version"][0]
    entorno = [
        {"componente": "Sistema operativo", "version": platform.platform()},
        {"componente": "Arquitectura", "version": platform.machine()},
        {"componente": "Python", "version": sys.version.split()[0]},
        {"componente": "Node.js", "version": node_ver},
        {"componente": "Circom", "version": circom_ver},
        {"componente": "snarkjs", "version": snarkjs_ver},
        {"componente": "Powers of Tau", "version": f"pot.ptau ({POT_PTAU.stat().st_size} bytes)"},
    ]
    with (RESULTS_DIR / "entorno_ejecucion.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["componente", "version"])
        w.writeheader()
        w.writerows(entorno)

    # 1. Resuelto 3: cuadrado.circom
    comp_cuad = measure_command(
        [
            *tools["circom"],
            str(CIRCUITOS_DIR / "cuadrado.circom"),
            "--r1cs",
            "--wasm",
            "--sym",
            "-o",
            str(SALIDA_CUADRADO),
        ]
    )
    assert comp_cuad["returncode"] == 0, comp_cuad["stderr"]
    cuad_counts = parse_circom_compile_counts(str(comp_cuad["stdout"]))
    cuad_r1cs_res = measure_command(
        [*tools["snarkjs"], "r1cs", "info", str(SALIDA_CUADRADO / "cuadrado.r1cs")]
    )
    assert cuad_r1cs_res["returncode"] == 0, cuad_r1cs_res["stderr"]
    cuad_info = parse_r1cs_info(str(cuad_r1cs_res["stdout"]))

    cuadrado_rows: list[dict[str, object]] = []
    for x_val, expected_y in [(3, 9), (4, 16)]:
        inp = ENTRADAS_DIR / f"cuadrado_{x_val}.json"
        wtns = SALIDA_CUADRADO / f"witness_{x_val}.wtns"
        wtns_json = SALIDA_CUADRADO / f"witness_{x_val}.json"
        res_w = measure_command(
            [
                *tools["node"],
                str(SALIDA_CUADRADO / "cuadrado_js" / "generate_witness.js"),
                str(SALIDA_CUADRADO / "cuadrado_js" / "cuadrado.wasm"),
                str(inp),
                str(wtns),
            ]
        )
        assert res_w["returncode"] == 0, res_w["stderr"]
        exp_w = measure_command(
            [*tools["snarkjs"], "wtns", "export", "json", str(wtns), str(wtns_json)]
        )
        assert exp_w["returncode"] == 0, exp_w["stderr"]
        witness_vals = json.loads(wtns_json.read_text(encoding="utf-8"))
        # En Circom: [1, y (salida pública), x (entrada privada)]
        y_out = int(witness_vals[1])
        assert y_out == expected_y, f"Esperado y={expected_y}, obtenido {y_out}"
        cuadrado_rows.append(
            {
                "entrada_x": x_val,
                "salida_publica_y": y_out,
                "esperado_y": expected_y,
                "witness_vector": str(witness_vals),
                "estado": "PASA",
                "tiempo_ms": round(float(res_w["elapsed_ms"]), 2),
            }
        )
    with (RESULTS_DIR / "circom_cuadrado.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(cuadrado_rows[0].keys()))
        w.writeheader()
        w.writerows(cuadrado_rows)

    # 2. Propuesto 1: diferentes.circom (compilación con 5 repeticiones para mediana)
    compile_cmd = [
        *tools["circom"],
        str(CIRCUITOS_DIR / "diferentes.circom"),
        "--r1cs",
        "--wasm",
        "--sym",
        "-o",
        str(SALIDA_DIFERENTES),
    ]
    compile_times: list[float] = []
    last_comp_stdout = ""
    for _ in range(REPETICIONES):
        r = measure_command(compile_cmd)
        assert r["returncode"] == 0, r["stderr"]
        compile_times.append(float(r["elapsed_ms"]))
        last_comp_stdout = str(r["stdout"])

    dif_counts = parse_circom_compile_counts(last_comp_stdout)
    dif_r1cs_res = measure_command(
        [*tools["snarkjs"], "r1cs", "info", str(SALIDA_DIFERENTES / "diferentes.r1cs")]
    )
    assert dif_r1cs_res["returncode"] == 0, dif_r1cs_res["stderr"]
    dif_info = parse_r1cs_info(str(dif_r1cs_res["stdout"]))

    # 5 pruebas obligatorias de diferentes.circom
    casos_dif = [
        ("1", "0", "diferentes_1_0.json", True, "Bits válidos y distintos (delta=1, resultado=1)"),
        ("0", "1", "diferentes_0_1.json", True, "Bits válidos y distintos (delta=-1, resultado=1)"),
        ("1", "1", "diferentes_1_1.json", False, "Bits iguales: delta=0, resultado=0 != 1"),
        ("0", "0", "diferentes_0_0.json", False, "Bits iguales: delta=0, resultado=0 != 1"),
        ("2", "0", "diferentes_2_0.json", False, "a=2 incumple restricción de bit a(a-1)=0"),
    ]
    dif_rows: list[dict[str, object]] = []
    for a_v, b_v, fname, esperado_ok, motivo in casos_dif:
        inp = ENTRADAS_DIR / fname
        wtns = SALIDA_DIFERENTES / f"witness_{fname.replace('.json', '')}.wtns"
        if wtns.exists():
            wtns.unlink()
        res = measure_command(
            [
                *tools["node"],
                str(SALIDA_DIFERENTES / "diferentes_js" / "generate_witness.js"),
                str(SALIDA_DIFERENTES / "diferentes_js" / "diferentes.wasm"),
                str(inp),
                str(wtns),
            ]
        )
        ok = res["returncode"] == 0
        assert ok == esperado_ok, f"Caso ({a_v},{b_v}): esperado {esperado_ok}, obtenido {ok}"
        salida_pub = ""
        err_msg = ""
        if ok:
            tmp_json = SALIDA_DIFERENTES / f"witness_{fname}"
            measure_command([*tools["snarkjs"], "wtns", "export", "json", str(wtns), str(tmp_json)])
            vals = json.loads(tmp_json.read_text(encoding="utf-8"))
            salida_pub = str(vals[1])
            tmp_json.unlink(missing_ok=True)
        else:
            err_msg = extract_error_summary(str(res["stdout"]), str(res["stderr"]))
        dif_rows.append(
            {
                "a": a_v,
                "b": b_v,
                "archivo_entrada": fname,
                "resultado_esperado": "PASA" if esperado_ok else "FALLA",
                "resultado_obtenido": "PASA" if ok else "FALLA",
                "salida_publica": salida_pub if ok else "-",
                "motivo": motivo,
                "detalle_error": err_msg if not ok else "Sin error",
                "tiempo_ms": round(float(res["elapsed_ms"]), 2),
            }
        )
    with (RESULTS_DIR / "circom_diferentes.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(dif_rows[0].keys()))
        w.writeheader()
        w.writerows(dif_rows)

    # 3. Propuesto 2: Witness principal (a=1, b=0) con 5 repeticiones
    wtns_main = SALIDA_DIFERENTES / "witness.wtns"
    witness_cmd = [
        *tools["node"],
        str(SALIDA_DIFERENTES / "diferentes_js" / "generate_witness.js"),
        str(SALIDA_DIFERENTES / "diferentes_js" / "diferentes.wasm"),
        str(ENTRADAS_DIR / "diferentes_1_0.json"),
        str(wtns_main),
    ]
    witness_times: list[float] = []
    for _ in range(REPETICIONES):
        r = measure_command(witness_cmd)
        assert r["returncode"] == 0, r["stderr"]
        witness_times.append(float(r["elapsed_ms"]))

    # 4. Preparación de claves Groth16 con pot.ptau
    zkey_0 = SALIDA_DIFERENTES / "diferentes_0000.zkey"
    zkey_final = SALIDA_DIFERENTES / "diferentes_final.zkey"
    vkey_json = SALIDA_DIFERENTES / "verification_key.json"
    for f in (zkey_0, zkey_final, vkey_json):
        f.unlink(missing_ok=True)

    res_setup = measure_command(
        [
            *tools["snarkjs"],
            "groth16",
            "setup",
            str(SALIDA_DIFERENTES / "diferentes.r1cs"),
            str(POT_PTAU),
            str(zkey_0),
        ]
    )
    assert res_setup["returncode"] == 0, res_setup["stderr"]

    res_contrib = measure_command(
        [
            *tools["snarkjs"],
            "zkey",
            "contribute",
            str(zkey_0),
            str(zkey_final),
            "--name=Laboratorio 11",
            "-e=contribucion-educativa-lab11-unsaac-2026",
        ]
    )
    assert res_contrib["returncode"] == 0, res_contrib["stderr"]

    res_vkey = measure_command(
        [*tools["snarkjs"], "zkey", "export", "verificationkey", str(zkey_final), str(vkey_json)]
    )
    assert res_vkey["returncode"] == 0, res_vkey["stderr"]

    # Eliminar archivo intermedio 0000.zkey para dejar solo artefactos finales sin intermedios
    zkey_0.unlink(missing_ok=True)

    # 5. Generar prueba Groth16 (5 repeticiones)
    proof_json = SALIDA_DIFERENTES / "proof.json"
    public_json = SALIDA_DIFERENTES / "public.json"
    prove_cmd = [
        *tools["snarkjs"],
        "groth16",
        "prove",
        str(zkey_final),
        str(wtns_main),
        str(proof_json),
        str(public_json),
    ]
    prove_times: list[float] = []
    for _ in range(REPETICIONES):
        r = measure_command(prove_cmd)
        assert r["returncode"] == 0, r["stderr"]
        prove_times.append(float(r["elapsed_ms"]))

    # 6. Verificar prueba válida (5 repeticiones)
    verify_cmd = [
        *tools["snarkjs"],
        "groth16",
        "verify",
        str(vkey_json),
        str(public_json),
        str(proof_json),
    ]
    verify_times: list[float] = []
    verify_ok_stdout = ""
    for _ in range(REPETICIONES):
        r = measure_command(verify_cmd)
        assert r["returncode"] == 0, r["stderr"]
        verify_times.append(float(r["elapsed_ms"]))
        verify_ok_stdout = re.sub(r"\x1b\[[0-9;]*m", "", str(r["stdout"])).strip()

    # 7. Pruebas negativas Groth16
    # 7a. Alterar public.json (["1"] -> ["0"])
    public_alterado = SALIDA_DIFERENTES / "public_alterado.json"
    public_alterado.write_text('["0"]\n', encoding="utf-8")
    res_neg_pub = measure_command(
        [*tools["snarkjs"], "groth16", "verify", str(vkey_json), str(public_alterado), str(proof_json)]
    )
    neg_pub_out = re.sub(r"\x1b\[[0-9;]*m", "", (str(res_neg_pub["stdout"]) + " " + str(res_neg_pub["stderr"]))).strip()
    assert res_neg_pub["returncode"] != 0 or "INVALID" in neg_pub_out

    # 7b. Alterar copia de proof.json (cambiar último dígito de pi_a[0])
    proof_data = json.loads(proof_json.read_text(encoding="utf-8"))
    orig_pia0 = str(proof_data["pi_a"][0])
    new_last = "2" if orig_pia0[-1] == "1" else "1"
    proof_data["pi_a"][0] = orig_pia0[:-1] + new_last
    proof_alterado = SALIDA_DIFERENTES / "proof_alterado.json"
    proof_alterado.write_text(json.dumps(proof_data, indent=1) + "\n", encoding="utf-8")
    res_neg_proof = measure_command(
        [*tools["snarkjs"], "groth16", "verify", str(vkey_json), str(public_json), str(proof_alterado)]
    )
    neg_proof_out = re.sub(r"\x1b\[[0-9;]*m", "", (str(res_neg_proof["stdout"]) + " " + str(res_neg_proof["stderr"]))).strip()
    assert res_neg_proof["returncode"] != 0 or "INVALID" in neg_proof_out

    # 7c. Witness inválido (ejemplo (1,1) y (2,0))
    err_wtns_11 = dif_rows[2]["detalle_error"]
    err_wtns_20 = dif_rows[4]["detalle_error"]

    groth16_pruebas = [
        {
            "prueba": "Verificación Groth16 válida",
            "archivos": "verification_key.json + public.json + proof.json",
            "codigo_salida": 0,
            "resultado": "ACEPTADA (OK!)",
            "salida_snarkjs": verify_ok_stdout,
        },
        {
            "prueba": "Negativa 1: public.json alterado (1 -> 0)",
            "archivos": "verification_key.json + public_alterado.json + proof.json",
            "codigo_salida": int(res_neg_pub["returncode"]),
            "resultado": "RECHAZADA (INVALID)",
            "salida_snarkjs": neg_pub_out,
        },
        {
            "prueba": "Negativa 2: proof.json alterado (pi_a[0])",
            "archivos": "verification_key.json + public.json + proof_alterado.json",
            "codigo_salida": int(res_neg_proof["returncode"]),
            "resultado": "RECHAZADA (INVALID)",
            "salida_snarkjs": neg_proof_out,
        },
        {
            "prueba": "Witness con entrada inválida (a=1, b=1)",
            "archivos": "diferentes_1_1.json -> generate_witness.js",
            "codigo_salida": 1,
            "resultado": "ERROR DE RESTRICCIÓN",
            "salida_snarkjs": str(err_wtns_11),
        },
        {
            "prueba": "Witness con entrada no binaria (a=2, b=0)",
            "archivos": "diferentes_2_0.json -> generate_witness.js",
            "codigo_salida": 1,
            "resultado": "ERROR DE RESTRICCIÓN",
            "salida_snarkjs": str(err_wtns_20),
        },
    ]
    with (RESULTS_DIR / "groth16_pruebas.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(groth16_pruebas[0].keys()))
        w.writeheader()
        w.writerows(groth16_pruebas)

    # 8. Tabla de tiempos (mediana de 5 repeticiones)
    tiempos_rows = []
    for etapa, vals in [
        ("Compilación (circom)", compile_times),
        ("Cálculo de witness (node/wasm)", witness_times),
        ("Generación de prueba (groth16 prove)", prove_times),
        ("Verificación de prueba (groth16 verify)", verify_times),
    ]:
        tiempos_rows.append(
            {
                "etapa": etapa,
                "repeticiones": len(vals),
                "min_ms": round(min(vals), 2),
                "mediana_ms": round(statistics.median(vals), 2),
                "max_ms": round(max(vals), 2),
                "muestras_ms": ";".join(f"{v:.2f}" for v in vals),
            }
        )
    # También registrar tiempos únicos de setup (no repetibles sin regenerar claves)
    tiempos_setup = {
        "setup_ms": round(float(res_setup["elapsed_ms"]), 2),
        "contribute_ms": round(float(res_contrib["elapsed_ms"]), 2),
        "export_vkey_ms": round(float(res_vkey["elapsed_ms"]), 2),
    }
    with (RESULTS_DIR / "tiempos_groth16.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(tiempos_rows[0].keys()))
        w.writeheader()
        w.writerows(tiempos_rows)

    # 9. Tamaños de artefactos (en bytes)
    artefactos_spec = [
        ("diferentes.r1cs", SALIDA_DIFERENTES / "diferentes.r1cs", "Sistema de restricciones R1CS binario"),
        ("witness.wtns", wtns_main, "Vector witness privado+público (NO se envía al verificador)"),
        ("diferentes_final.zkey", zkey_final, "Clave de prueba Groth16 (solo educativa)"),
        ("verification_key.json", vkey_json, "Clave pública de verificación Groth16"),
        ("proof.json", proof_json, "Prueba sucinta Groth16 (puntos G1/G2)"),
        ("public.json", public_json, "Salidas/entradas públicas verificadas ([\"1\"])"),
    ]
    artefactos_rows = []
    for nombre, path, rol in artefactos_spec:
        sz = path.stat().st_size
        artefactos_rows.append(
            {
                "archivo": nombre,
                "bytes": sz,
                "kib": round(sz / 1024, 3),
                "rol": rol,
            }
        )
    with (RESULTS_DIR / "artefactos_tamanos.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(artefactos_rows[0].keys()))
        w.writeheader()
        w.writerows(artefactos_rows)

    # Limpiar witnesses temporales de casos individuales para dejar salida limpia
    for tmp in SALIDA_DIFERENTES.glob("witness_diferentes_*.wtns"):
        tmp.unlink(missing_ok=True)

    resumen = {
        "entorno": entorno,
        "python_resueltos": python_summary,
        "cuadrado": {
            "compile_counts": cuad_counts,
            "r1cs_info": cuad_info,
            "pruebas": cuadrado_rows,
        },
        "diferentes": {
            "compile_counts": dif_counts,
            "r1cs_info": dif_info,
            "pruebas": dif_rows,
        },
        "groth16": {
            "pruebas": groth16_pruebas,
            "tiempos": tiempos_rows,
            "tiempos_setup": tiempos_setup,
            "artefactos": artefactos_rows,
            "public_json": json.loads(public_json.read_text(encoding="utf-8")),
            "proof_protocol": proof_data.get("protocol"),
            "proof_curve": proof_data.get("curve"),
        },
    }
    (RESULTS_DIR / "resumen_completo.json").write_text(
        json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return resumen


if __name__ == "__main__":
    out = run_all_experiments()
    print("=== RESUMEN EXPERIMENTAL COMPLETADO ===")
    print("Cuadrado R1CS:", {k: v for k, v in out["cuadrado"]["r1cs_info"].items() if k != "raw"})
    print("Diferentes R1CS:", {k: v for k, v in out["diferentes"]["r1cs_info"].items() if k != "raw"})
    print("Tiempos mediana (ms):")
    for row in out["groth16"]["tiempos"]:
        print(f"  {row['etapa']}: {row['mediana_ms']} ms (min={row['min_ms']}, max={row['max_ms']})")
    print("Artefactos (bytes):")
    for row in out["groth16"]["artefactos"]:
        print(f"  {row['archivo']}: {row['bytes']} B")
