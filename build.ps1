param([switch]$Ghost)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $python = '.\.venv\Scripts\python.exe'
    $name = if ($Ghost) { "Karasu-Ghost" } else { "Karasu" }
    $entry = if ($Ghost) { "ghost_launcher.py" } else { "main.py" }
    & $python -m PyInstaller --onefile --name $name --specpath build --log-level WARN --noupx `
        --add-data "$PSScriptRoot\hand_landmarker.task;." `
        --add-data "$PSScriptRoot\selfie.tflite;." `
        --collect-binaries mediapipe "$PSScriptRoot\$entry"
    if ($LASTEXITCODE) { throw 'Build failed' }
    & .\dist\$name.exe --check-models
    if ($LASTEXITCODE) { throw 'Model test failed' }
    $hash = (Get-FileHash .\dist\$name.exe -Algorithm SHA256).Hash
    "$hash  $name.exe" | Set-Content .\dist\$name.exe.sha256 -Encoding ascii
} finally {
    Pop-Location
}
