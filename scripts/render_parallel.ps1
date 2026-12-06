param(
    [Parameter(Mandatory=$true)][string]$Work,
    [Parameter(Mandatory=$true)][double]$To,
    [double]$From = 0,
    [int]$Segments = 3,
    [int]$Fps = 25,
    [int]$Width = 1080,
    [int]$Height = 1920,
    [string]$OutDir = ''
)
$ErrorActionPreference = 'Stop'
$Work = (Resolve-Path -LiteralPath $Work).Path
$dashi = if ($env:DASHI_HOME) { $env:DASHI_HOME } else { Join-Path $HOME '.codex\skills\dashi-animationstyle' }
$renderer = Join-Path $dashi 'pipeline\render.mjs'
if (-not (Test-Path -LiteralPath $renderer)) { throw "dashi renderer not found: $renderer" }
if (-not (Test-Path -LiteralPath (Join-Path $Work 'index.html'))) { throw "index.html not found in $Work" }
if ($Segments -lt 1 -or $To -le $From) { throw 'Invalid segment range' }
if (-not $OutDir) { $OutDir = Join-Path $Work 'parts' }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$env:RENDER_WIDTH = [string]$Width
$env:RENDER_HEIGHT = [string]$Height
$span = ($To - $From) / $Segments
$processes = @()
for ($i = 0; $i -lt $Segments; $i++) {
    $start = $From + $span * $i
    $end = if ($i -eq $Segments - 1) { $To } else { $From + $span * ($i + 1) }
    $output = Join-Path $OutDir ("part{0}.mp4" -f ($i + 1))
    $stdout = Join-Path $OutDir ("part{0}.out.log" -f ($i + 1))
    $stderr = Join-Path $OutDir ("part{0}.err.log" -f ($i + 1))
    $nodeArgs = @($renderer, (Join-Path $Work 'index.html'), '--from', [string]$start, '--to', [string]$end, '--fps', [string]$Fps, '--format', 'jpeg', '--quality', '95', '--no-audio', '-o', $output)
    $processes += Start-Process -FilePath 'node' -ArgumentList $nodeArgs -RedirectStandardOutput $stdout -RedirectStandardError $stderr -WindowStyle Hidden -PassThru
}
try {
    $processes | Wait-Process -Timeout 3600
    $failed = @($processes | Where-Object { $_.ExitCode -ne 0 })
    if ($failed.Count) {
        foreach ($process in $failed) { Get-Content -LiteralPath (Join-Path $OutDir ("part{0}.err.log" -f ($process.Id))) -Tail 40 -ErrorAction SilentlyContinue }
        throw "$($failed.Count) render process(es) failed; inspect part logs"
    }
} finally {
    $running = @($processes | Where-Object { -not $_.HasExited })
    if ($running.Count) { $running | Stop-Process -Force }
}
Get-ChildItem -LiteralPath $OutDir -Filter 'part*.mp4' | Select-Object FullName,Length
