# Builds a standalone Windows executable (dist\GearFighters\GearFighters.exe)
# using PyInstaller. Run from the project root: .\build.ps1

$ErrorActionPreference = "Stop"

if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Host "Installing PyInstaller..."
    python -m pip install pyinstaller
}

pyinstaller --noconfirm --windowed --name "GearFighters" main.py

Write-Host "Build complete: dist\GearFighters\GearFighters.exe"
