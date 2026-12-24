# JARVIS kurulumu (Windows):  irm <raw-url>/install.ps1 | iex
$ErrorActionPreference = "Stop"
$JarvisDir = if ($env:JARVIS_DIR) { $env:JARVIS_DIR } else { "$HOME\jarvis" }
Write-Host "==> JARVIS Core kuruluyor: $JarvisDir"
# 1) Bağımlılıklar
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  winget install --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  winget install --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  winget install --id Git.Git --accept-source-agreements --accept-package-agreements
}
# 2) Proje
if (-not (Test-Path "$JarvisDir\server")) {
  $RepoUrl = if ($env:JARVIS_REPO) { $env:JARVIS_REPO } else { "https://github.com/SENIN_HESAP/jarvis.git" }
  git clone $RepoUrl $JarvisDir
  if ($LASTEXITCODE -ne 0) { throw "Repo bulunamadı; zip'i $JarvisDir icine acip tekrar calistirin." }
}
# 3) venv + bağımlılıklar
Set-Location "$JarvisDir\server"
python -m venv .venv
& "$JarvisDir\server\.venv\Scripts\Activate.ps1"
pip install --upgrade pip
pip install -r requirements.txt
# 4) Başlangıçta çalıştır (Görev Zamanlayıcı)
$action  = New-ScheduledTaskAction -Execute "$JarvisDir\server\.venv\Scripts\python.exe" -Argument "main.py" -WorkingDirectory "$JarvisDir\server"
$trigger = New-ScheduledTaskTrigger -AtLogOn
if (Get-ScheduledTask -TaskName "JARVIS" -ErrorAction SilentlyContinue) {
  Unregister-ScheduledTask -TaskName "JARVIS" -Confirm:$false
}
Register-ScheduledTask -TaskName "JARVIS" -Action $action -Trigger $trigger
Write-Host "==> Bitti. Health check: curl http://localhost:8765/health"
