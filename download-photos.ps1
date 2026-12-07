$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$raw = Get-Content -Raw -Encoding UTF8 'assets/config.js'
$json = ($raw -split 'window.KW_CONFIG = ', 2)[1].Trim().TrimEnd(';')
$config = ConvertFrom-Json $json
foreach ($item in $config.photos.PSObject.Properties) {
    $p = $item.Value
    $target = Join-Path $PSScriptRoot $p.local
    if ((Test-Path $target) -and (Get-Item $target).Length -gt 1000) { Write-Host "Already cached: $($item.Name)"; continue }
    $ok = $false
    foreach ($url in @($p.url, $p.original) | Select-Object -Unique) {
        try {
            $response = Invoke-WebRequest -UseBasicParsing -Uri $url -UserAgent 'KingsWayWebsite/2.0 (licensed Wikimedia photo cache)' -TimeoutSec 35 -OutFile "$target.tmp" -PassThru
            $bytes = [System.IO.File]::ReadAllBytes("$target.tmp")
            if ($bytes.Length -lt 4 -or $bytes[0] -ne 255 -or $bytes[1] -ne 216) { throw 'Not a JPEG image' }
            Move-Item -Force "$target.tmp" $target
            Write-Host "Saved: $($item.Name)" -ForegroundColor Green
            $ok = $true; break
        } catch { Remove-Item "$target.tmp" -Force -ErrorAction SilentlyContinue; Write-Host "Retrying $($item.Name)" }
    }
    if (-not $ok) { Write-Host "Could not download $($item.Name). Open $($p.source)" -ForegroundColor Yellow }
}
