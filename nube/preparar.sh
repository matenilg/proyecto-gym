#!/usr/bin/env bash
# Prepara la máquina de la nube de Claude (claude.ai/code) para trabajar en el proyecto.
# Se configura como «script de preparación» del entorno: corre al iniciar cada sesión en la nube.
# En el PC no hace falta (ya está todo instalado).
set -euo pipefail
cd "$(dirname "$0")/.."

# v1: Python con sus librerías, en un entorno virtual (.venv), igual que en el PC.
python3 -m venv .venv
.venv/bin/pip install --quiet -r v1/requirements.txt

# v2: librerías de npm (versiones exactas de package-lock.json) y Chromium para las pruebas en navegador.
cd v2
npm ci --no-audit --no-fund
# La nube ya trae Chromium y su red bloquea la descarga; solo se baja si la máquina no lo tiene.
if [ -x /opt/pw-browsers/chromium ]; then
  echo "Chromium: se usa el que ya trae la nube."
else
  npx playwright install --with-deps chromium
fi

echo "Listo: v1 (.venv) y v2 (node_modules + Chromium)."
