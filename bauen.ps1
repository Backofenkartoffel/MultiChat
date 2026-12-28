# Baut dist\MultiChat-Setup.exe. Braucht: python -m pip install -r requirements.txt
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = if ($env:MC_PYTHON) { $env:MC_PYTHON } else { 'python' }
# Das OBS-Plugin kommt fertig gebaut aus dem Repo MultiChat-OBS-Tools (frueher MultiChat-OBS), das daneben liegen muss.
$plugin = '..\MultiChat-OBS-Tools', '..\MultiChat-OBS' | Where-Object { Test-Path "$_\dist\multichat-obs.dll" } | Select-Object -First 1
if ($plugin) {
  New-Item -ItemType Directory -Force obs | Out-Null
  Copy-Item $plugin\dist\* obs\
}
if (-not (Test-Path obs\multichat-obs.dll)) { throw 'obs\multichat-obs.dll fehlt: erst MultiChat-OBS-Tools bauen' }
New-Item -ItemType Directory -Force build | Out-Null
& $python angaben.py build\angaben.txt
if ($LASTEXITCODE) { throw 'Angaben fehlgeschlagen' }
& $python -m PyInstaller --noconfirm --log-level WARN --onefile --windowed --name MultiChat-Setup `
  --version-file "$PSScriptRoot\build\angaben.txt" --icon "$PSScriptRoot\icon.ico" --add-data "$PSScriptRoot\web;web" --add-data "$PSScriptRoot\obs;obs" `
  --workpath build --specpath build --distpath dist server.py
if ($LASTEXITCODE) { throw 'Bauen fehlgeschlagen' }
# Dieselbe EXE unter anderem Namen installiert nur das OBS-Plugin und was es braucht.
Copy-Item dist\MultiChat-Setup.exe dist\MultiChat-OBS-Setup.exe
Get-FileHash dist\MultiChat-Setup.exe
