#!/bin/bash
# Inicia o backend ArcVault a partir do diretório do próprio script
cd "$(dirname "$0")" || exit

source venv/bin/activate

cd backend || exit

exec python run.py
