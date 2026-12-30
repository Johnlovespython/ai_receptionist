# Run the app and share it on your free ngrok HTTPS address.
# Usage: powershell -ExecutionPolicy Bypass -File scripts\share.ps1
param([int]$Port = 8000)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$python = Join-Path $root "venv\Scripts\python.exe"

$ngrok = (Get-Command ngrok -ErrorAction SilentlyContinue).Source
if (-not $ngrok) {
    throw "ngrok is missing. Run: winget install Ngrok.Ngrok   Then open a new terminal."
}
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    throw "Port $port is already in use. Stop the running server, or add -Port 8001."
}

$server = Start-Process $python "-m uvicorn app.main:app --host 127.0.0.1 --port $port" `
    -WorkingDirectory $root -NoNewWindow -PassThru
try {
    Write-Host "Loading models. The first start downloads about 3.5 GB."
    while ($true) {
        if ($server.HasExited) { throw "The server stopped. See the error above." }
        try {
            $health = Invoke-RestMethod "http://127.0.0.1:$port/api/health" -TimeoutSec 3
            if ($health.speech_ready.Count -eq 3) { break }
        } catch [System.Net.WebException] { }
        Start-Sleep -Seconds 1
    }
    Write-Host "Ready. Share the Forwarding address below. Press Ctrl+C to stop."
    & $ngrok http $port
} finally {
    if (-not $server.HasExited) { & taskkill /PID $server.Id /T /F | Out-Null }
}
