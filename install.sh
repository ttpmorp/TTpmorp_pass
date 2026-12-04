#!/bin/bash

# Script de Instalação do ArcVault
# Este script configura o gerenciador de senhas ArcVault

echo "=========================================="
echo "ArcVault - Gerenciador de Senhas Empresarial"
echo "Script de Instalação"
echo "=========================================="
echo ""

# Cores para saída
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # Sem cor

# Verificar se está rodando como root
if [ "$EUID" -eq 0 ]; then 
   echo -e "${RED}Por favor, não execute como root${NC}"
   exit 1
fi

# Obter o diretório onde o script está localizado
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Etapa 1: Verificando pré-requisitos..."

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 não está instalado. Por favor, instale o Python 3.8 ou superior.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓ Versão do Python: $PYTHON_VERSION${NC}"

# Verificar MySQL
if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}Cliente MySQL não encontrado. Por favor, certifique-se de que o MySQL está instalado.${NC}"
else
    echo -e "${GREEN}Cliente MySQL encontrado${NC}"
fi

echo ""
echo "Etapa 2: Configurando ambiente virtual Python..."

# Criar ambiente virtual
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}Ambiente virtual criado${NC}"
else
    echo -e "${GREEN}Ambiente virtual já existe${NC}"
fi

# Ativar ambiente virtual
source venv/bin/activate

# Atualizar pip
pip install --upgrade pip -q

echo ""
echo "Etapa 3: Instalando dependências Python..."

pip install -r backend/requirements.txt -q

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependências instaladas${NC}"
else
    echo -e "${RED}✗ Falha ao instalar dependências${NC}"
    exit 1
fi

echo ""
echo "Etapa 4: Configurando arquivo de ambiente..."

if [ ! -f "backend/.env" ]; then
    cp backend/.env.example backend/.env
    echo -e "${GREEN}Arquivo de ambiente criado (backend/.env)${NC}"
    echo -e "${YELLOW}Por favor, edite o backend/.env com sua configuração${NC}"
else
    echo -e "${GREEN}Arquivo de ambiente já existe${NC}"
fi

echo ""
echo "Etapa 5: Instruções de configuração do banco de dados..."
echo ""
echo "Para completar a instalação, execute os seguintes comandos SQL no MySQL:"
echo ""
echo "  mysql -u root -p < database/schema.sql"
echo ""
echo "Ou crie manualmente o banco de dados e usuário:"
echo ""
echo "  CREATE DATABASE arcvault CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
echo "  CREATE USER 'arcvault_user'@'localhost' IDENTIFIED BY 'arcvault_password';"
echo "  GRANT ALL PRIVILEGES ON arcvault.* TO 'arcvault_user'@'localhost';"
echo "  FLUSH PRIVILEGES;"
echo ""

echo ""
echo "=========================================="
echo "Resumo da Instalação"
echo "=========================================="
echo ""
echo -e "${GREEN}Ambiente virtual criado${NC}"
echo -e "${GREEN}Dependências instaladas${NC}"
echo -e "${GREEN}Arquivo de configuração criado${NC}"
echo ""
echo "Próximos passos:"
echo ""
echo "1. Configure o banco de dados em backend/.env"
echo "2. Execute o schema SQL: mysql -u root -p < database/schema.sql"
echo "3. Inicie o servidor:"
echo "   source venv/bin/activate"
echo "   python backend/run.py"
echo ""
echo "4. Instale a extensão no Chrome:"
echo "   - Abra o Chrome e vá para chrome://extensions/"
echo "   - Ative 'Modo de desenvolvedor'"
echo "   - Clique em 'Carregar sem compactação'"
echo "   - Selecione a pasta 'extension'"
echo ""
echo "Login padrão: suporte / suporte (mestre do setor de TI)"
echo ""
echo "O endereço da API é detectado automaticamente pela extensão."
echo "Para fixar outro servidor, use a aba Perfil → Servidor no popup."
echo ""
echo -e "${GREEN}Instalação concluída!${NC}"
