# verificar_entregables.ps1 - Comprueba que no falten PDFs ni CSV de los laboratorios.
# Uso:  .\verificar_entregables.ps1            (solo reporta)
#       .\verificar_entregables.ps1 -Restaurar (restaura desde git los versionados borrados)
param([switch]$Restaurar)
Set-Location $PSScriptRoot
$problemas = 0

function Primer-Pdf($dir, $patrones) {
    foreach ($p in $patrones) {
        $f = Get-ChildItem -Path $dir -Filter $p -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($f) { return $f }
    }
    return $null
}

Write-Host "== PDFs y CSV por laboratorio ==" -ForegroundColor Cyan
$labs = Get-ChildItem -Directory | Where-Object { $_.Name -like 'lab_*' -or $_.Name -like 'labo *' } | Sort-Object Name
foreach ($l in $labs) {
    $guia = Primer-Pdf $l.FullName @('Guia*.pdf')
    $inf = $null
    foreach ($c in @('latex\main.pdf', 'informe pdf de lab_03\main.pdf', 'informe_GUIA_*.pdf')) {
        $cand = Get-ChildItem -Path (Join-Path $l.FullName $c) -File -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cand) { $inf = $cand; break }
    }
    $csv = (Get-ChildItem -Path $l.FullName -Recurse -Filter *.csv -File -ErrorAction SilentlyContinue |
            Where-Object { $_.FullName -notmatch '\\(\.venv|datasets|corpus)\\' } | Measure-Object).Count
    $okG = [bool]$guia; $okI = [bool]$inf
    if (-not $okG -or -not $okI) { $problemas++ }
    $color = if ($okG -and $okI) { 'Green' } else { 'Red' }
    Write-Host ("{0,-10} guia:{1,-5} informe:{2,-5} csv:{3,3}" -f $l.Name, $(if ($okG) {'OK'} else {'FALTA'}), $(if ($okI) {'OK'} else {'FALTA'}), $csv) -ForegroundColor $color
}

Write-Host "`n== Archivos versionados borrados ==" -ForegroundColor Cyan
$borrados = @(git -c core.quotepath=off ls-files -d)
if ($borrados.Count -eq 0) {
    Write-Host "Ninguno." -ForegroundColor Green
} else {
    $problemas += $borrados.Count
    $borrados | ForEach-Object { Write-Host "  BORRADO: $_" -ForegroundColor Red }
    if ($Restaurar) {
        foreach ($p in $borrados) {
            $dir = Split-Path -Parent $p
            if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
            $full = Join-Path $PSScriptRoot $p
            cmd /c "git cat-file blob `"HEAD:$p`" > `"$full`" 2>nul"
            if (Test-Path -LiteralPath $p) { Write-Host "  restaurado: $p" -ForegroundColor Yellow }
        }
    } else {
        Write-Host "Use -Restaurar para recuperarlos desde HEAD." -ForegroundColor Yellow
    }
}

if ($problemas -eq 0) { Write-Host "`nTODO OK" -ForegroundColor Green } else { Write-Host "`nProblemas detectados: $problemas" -ForegroundColor Red }
