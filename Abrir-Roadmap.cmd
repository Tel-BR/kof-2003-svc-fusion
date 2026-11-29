@echo off
rem Gera o painel do roadmap a partir dos .md e abre no navegador.
rem Builds the roadmap dashboard from the Markdown tracker and opens it.
cd /d "%~dp0"
python tools\roadmap\build_roadmap.py
if errorlevel 1 (
  echo.
  echo Nao foi possivel gerar o painel. Confira se o Python esta instalado.
  pause
  exit /b 1
)
start "" "private\roadmap\roadmap.html"
