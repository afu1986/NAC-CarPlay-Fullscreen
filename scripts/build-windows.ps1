$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$component = 'components/carplay_fullscreen'
$helpers = "$component/helpers"
python -m PyInstaller --noconfirm --clean --onefile --console --noupx `
  --name NAC-CarPlay-Fullscreen `
  --add-data "${component}/44.07.33.32.json:${component}" `
  --add-data "${component}/deploy.sh:${component}" `
  --add-data "${helpers}/foreground.sh:${helpers}" `
  --add-data "${helpers}/foreground-stream.sh:${helpers}" `
  --add-data "${helpers}/sidebar-picking:${helpers}" `
  --add-data "${helpers}/nac-carplay-sidebar-picking.service:${helpers}" `
  windows_launcher.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$exe = 'dist/NAC-CarPlay-Fullscreen.exe'
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -Path "$exe.sha256" -Value "$hash  NAC-CarPlay-Fullscreen.exe" -Encoding ascii
