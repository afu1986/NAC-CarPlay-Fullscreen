$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$component = 'components/carplay_fullscreen'
$helpers = "$component/helpers"
$projection = 'components/projection'
python -m PyInstaller --noconfirm --clean --onefile --console --noupx `
  --name NAC-Carplay-AndroidAuto-fullscreen `
  --add-data "${component}/44.07.33.32.json:${component}" `
  --add-data "${component}/deploy.sh:${component}" `
  --add-data "${helpers}/foreground.sh:${helpers}" `
  --add-data "${helpers}/foreground-stream.sh:${helpers}" `
  --add-data "${helpers}/sidebar-picking:${helpers}" `
  --add-data "${helpers}/nac-carplay-sidebar-picking.service:${helpers}" `
  --add-data "${projection}/42.03.31.32.json:${projection}" `
  --add-data "${projection}/44.06.44.22.json:${projection}" `
  --add-data "${projection}/44.07.05.22.json:${projection}" `
  --add-data "${projection}/44.07.33.32.json:${projection}" `
  --add-data "${projection}/restore-0.3.1.tsv:${projection}" `
  --add-data "${projection}/deploy.sh:${projection}" `
  --add-data "${projection}/mounts.sh:${projection}" `
  --add-data "${projection}/helpers:${projection}/helpers" `
  windows_launcher.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$exe = 'dist/NAC-Carplay-AndroidAuto-fullscreen.exe'
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -Path "$exe.sha256" -Value "$hash  NAC-Carplay-AndroidAuto-fullscreen.exe" -Encoding ascii
