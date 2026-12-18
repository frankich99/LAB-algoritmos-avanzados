# Script reproducible para Circom 2 y snarkjs (Laboratorio 11 - UNSAAC 2026-II)
# Ejecutar desde la raiz del repositorio o desde la carpeta circuitos/

$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
$CircuitosDir = $PSScriptRoot
$SalidaCuadrado = Join-Path $CircuitosDir "salida\cuadrado"
$SalidaDiferentes = Join-Path $CircuitosDir "salida\diferentes"
$EntradasDir = Join-Path $CircuitosDir "entradas"
$PotFile = Join-Path $CircuitosDir "pot.ptau"
$SnarkjsCmd = Join-Path $RootDir "node_modules\.bin\snarkjs.cmd"

if (-not (Test-Path $SnarkjsCmd)) {
    throw "No se encontro snarkjs en $SnarkjsCmd. Ejecuta 'npm install' en la raiz primero."
}
if (-not (Test-Path $PotFile)) {
    throw "No se encontro $PotFile."
}

New-Item -ItemType Directory -Force -Path $SalidaCuadrado, $SalidaDiferentes | Out-Null

Write-Host "=== 1. Compilando cuadrado.circom ===" -ForegroundColor Cyan
circom (Join-Path $CircuitosDir "cuadrado.circom") --r1cs --wasm --sym -o $SalidaCuadrado
& $SnarkjsCmd r1cs info (Join-Path $SalidaCuadrado "cuadrado.r1cs")

foreach ($val in @("3", "4")) {
    $inp = Join-Path $EntradasDir "cuadrado_$val.json"
    $wtns = Join-Path $SalidaCuadrado "witness_$val.wtns"
    $wtnsJson = Join-Path $SalidaCuadrado "witness_$val.json"
    node (Join-Path $SalidaCuadrado "cuadrado_js\generate_witness.js") `
         (Join-Path $SalidaCuadrado "cuadrado_js\cuadrado.wasm") $inp $wtns
    & $SnarkjsCmd wtns export json $wtns $wtnsJson
    Write-Host "cuadrado(x=$val) -> $(Get-Content $wtnsJson -Raw)"
}

Write-Host "`n=== 2. Compilando diferentes.circom ===" -ForegroundColor Cyan
circom (Join-Path $CircuitosDir "diferentes.circom") --r1cs --wasm --sym -o $SalidaDiferentes
& $SnarkjsCmd r1cs info (Join-Path $SalidaDiferentes "diferentes.r1cs")

Write-Host "`n=== 3. Probando las 5 entradas de diferentes.circom ===" -ForegroundColor Cyan
$casos = @("diferentes_1_0", "diferentes_0_1", "diferentes_1_1", "diferentes_0_0", "diferentes_2_0")
foreach ($caso in $casos) {
    $inp = Join-Path $EntradasDir "$caso.json"
    $wtns = Join-Path $SalidaDiferentes "witness_$caso.wtns"
    Write-Host "Probando $caso ($(Get-Content $inp -Raw)):"
    $ErrorActionPreference = "Continue"
    node (Join-Path $SalidaDiferentes "diferentes_js\generate_witness.js") `
         (Join-Path $SalidaDiferentes "diferentes_js\diferentes.wasm") $inp $wtns
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  -> PASA (witness generado en $wtns)" -ForegroundColor Green
    } else {
        Write-Host "  -> FALLA (restriccion incumplida, exit=$LASTEXITCODE)" -ForegroundColor Yellow
    }
    $ErrorActionPreference = "Stop"
}

Write-Host "`n=== 4. Generando witness principal (a=1, b=0) ===" -ForegroundColor Cyan
node (Join-Path $SalidaDiferentes "diferentes_js\generate_witness.js") `
     (Join-Path $SalidaDiferentes "diferentes_js\diferentes.wasm") `
     (Join-Path $EntradasDir "diferentes_1_0.json") `
     (Join-Path $SalidaDiferentes "witness.wtns")

Write-Host "`n=== 5. Preparando claves Groth16 con pot.ptau ===" -ForegroundColor Cyan
& $SnarkjsCmd groth16 setup (Join-Path $SalidaDiferentes "diferentes.r1cs") $PotFile (Join-Path $SalidaDiferentes "diferentes_0000.zkey")
& $SnarkjsCmd zkey contribute (Join-Path $SalidaDiferentes "diferentes_0000.zkey") (Join-Path $SalidaDiferentes "diferentes_final.zkey") --name="Laboratorio 11" -e="entropia-educativa-lab11-unsaac-2026"
& $SnarkjsCmd zkey export verificationkey (Join-Path $SalidaDiferentes "diferentes_final.zkey") (Join-Path $SalidaDiferentes "verification_key.json")

Write-Host "`n=== 6. Generando y verificando prueba Groth16 ===" -ForegroundColor Cyan
& $SnarkjsCmd groth16 prove (Join-Path $SalidaDiferentes "diferentes_final.zkey") (Join-Path $SalidaDiferentes "witness.wtns") (Join-Path $SalidaDiferentes "proof.json") (Join-Path $SalidaDiferentes "public.json")
& $SnarkjsCmd groth16 verify (Join-Path $SalidaDiferentes "verification_key.json") (Join-Path $SalidaDiferentes "public.json") (Join-Path $SalidaDiferentes "proof.json")

Write-Host "`n=== 7. Verificaciones negativas (public.json y proof.json alterados) ===" -ForegroundColor Cyan
'["0"]' | Set-Content -Path (Join-Path $SalidaDiferentes "public_alterado.json") -Encoding ascii
$proofObj = Get-Content (Join-Path $SalidaDiferentes "proof.json") -Raw | ConvertFrom-Json
$origVal = $proofObj.pi_a[0]
$lastChar = $origVal.Substring($origVal.Length - 1)
$newChar = if ($lastChar -eq "1") { "2" } else { "1" }
$proofObj.pi_a[0] = $origVal.Substring(0, $origVal.Length - 1) + $newChar
$proofObj | ConvertTo-Json -Depth 5 | Set-Content -Path (Join-Path $SalidaDiferentes "proof_alterado.json") -Encoding ascii

$ErrorActionPreference = "Continue"
Write-Host "Prueba negativa 1 (public_alterado.json):"
& $SnarkjsCmd groth16 verify (Join-Path $SalidaDiferentes "verification_key.json") (Join-Path $SalidaDiferentes "public_alterado.json") (Join-Path $SalidaDiferentes "proof.json")
Write-Host "Prueba negativa 2 (proof_alterado.json):"
& $SnarkjsCmd groth16 verify (Join-Path $SalidaDiferentes "verification_key.json") (Join-Path $SalidaDiferentes "public.json") (Join-Path $SalidaDiferentes "proof_alterado.json")
$ErrorActionPreference = "Stop"

Write-Host "`nFlujo completo finalizado." -ForegroundColor Green
