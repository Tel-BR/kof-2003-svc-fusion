@echo off
rem Abre a ferramenta interativa de ajuste de cortes e edicao de cores (Color Edit).
rem Opens the interactive crop adjustment and Color Edit tool.
cd /d "%~dp0"
python tools\kof2003\import_slot\crop_adjuster.py
if errorlevel 1 (
  echo.
  echo Erro ao abrir a ferramenta. Confira se o Python e as dependencias estao instalados.
  pause
  exit /b 1
)
