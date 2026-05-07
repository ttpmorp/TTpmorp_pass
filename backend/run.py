#!/usr/bin/env python3
"""
ttpmorp_pass - Gerenciador de Senhas Empresarial
Ponto de Entrada da API Backend
"""

import os
import sys
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Adicionar o diretório app ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

app = create_app()

if __name__ == '__main__':
    # Obter configuração das variáveis de ambiente
    host = os.environ.get('FLASK_HOST', '0.0.0.0')
    port = int(os.environ.get('FLASK_PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"Iniciando API ttpmorp_pass em {host}:{port}")
    print(f"Modo de depuração: {debug}")
    
    app.run(host=host, port=port, debug=debug)
