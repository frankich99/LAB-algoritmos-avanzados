# Área de Revisión y Defensa Individual — Laboratorio 11 (Grupo 5)

Guía breve para la verificación en vivo con el docente (todos los integrantes deben poder ejecutar y explicar estos puntos).

## 1. Comandos rápidos de demostración en vivo
- **Pruebas Python (R1CS y QAP):**
  ```powershell
  .\.venv\Scripts\python.exe python\pruebas_zkp.py
  .\.venv\Scripts\python.exe python\ejercicios_resueltos.py
  ```
- **Inspeccionar restricciones compiladas de `diferentes.circom`:**
  ```powershell
  .\node_modules\.bin\snarkjs r1cs info circuitos\salida\diferentes\diferentes.r1cs
  ```
- **Verificar prueba Groth16 válida y las 2 negativas:**
  ```powershell
  .\node_modules\.bin\snarkjs groth16 verify circuitos\salida\diferentes\verification_key.json circuitos\salida\diferentes\public.json circuitos\salida\diferentes\proof.json
  .\node_modules\.bin\snarkjs groth16 verify circuitos\salida\diferentes\verification_key.json circuitos\salida\diferentes\public_alterado.json circuitos\salida\diferentes\proof.json
  .\node_modules\.bin\snarkjs groth16 verify circuitos\salida\diferentes\verification_key.json circuitos\salida\diferentes\public.json circuitos\salida\diferentes\proof_alterado.json
  ```
- **Probar una entrada inválida en vivo (`(2, 0)`):**
  ```powershell
  node circuitos\salida\diferentes\diferentes_js\generate_witness.js circuitos\salida\diferentes\diferentes_js\diferentes.wasm circuitos\entradas\diferentes_2_0.json circuitos\salida\diferentes\tmp.wtns
  ```

## 2. Puntos clave que el docente puede preguntar
1. **R1CS:** En $\mathbf{w} = [1, x, v_1, y]$, la fila 0 verifica $x \cdot x = v_1$ y la fila 1 verifica $(v_1 + x + 5)\cdot 1 = y$. `[1,3,8,16]` falla fila 0; `[1,4,16,17]` falla fila 1.
2. **QAP:** $Z(t) = (t-1)(t-2) \equiv 2 + 98t + t^2 \pmod{101}$ vale $0$ en $t=1,2$ y $2$ en $t=3$.
3. **Circom:** `<==` asigna y restringe; `===` solo restringe; `<--` solo asigna (peligroso sin `===`). Las salidas de `main` ya son públicas: NO escribir `public [resultado]`.
4. **Groth16 y `pot.ptau`:** `pot.ptau` entra en `groth16 setup` junto con `diferentes.r1cs` para generar `.zkey` y `verification_key.json`. El verificador nunca recibe `witness.wtns`.
5. **Límites educativos:** $p=101$ no es seguro, $y=x^2+x+5$ deja despejar $x$, y dos bits distintos no demuestran colores físicos de bolas reales.
