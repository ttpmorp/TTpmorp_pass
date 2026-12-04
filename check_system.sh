#!/bin/bash
# Script de Verificação do ArcVault

echo "============================================================"
echo "ArcVault - Verificação do Sistema"
echo "============================================================"
echo ""

# Detecta o diretório do projeto a partir do próprio script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR" || exit 1

# Porta da API (mesma do backend/run.py)
API_PORT="${FLASK_PORT:-5011}"
API_HOST="${FLASK_HOST:-127.0.0.1}"
API_URL="http://${API_HOST}:${API_PORT}"

# Verificar se o servidor está rodando
echo "1️⃣ Verificando servidor Flask em ${API_URL}..."
if curl -s "${API_URL}/api/health" > /dev/null 2>&1; then
    echo "   ✅ Servidor está rodando!"
    echo "   $(curl -s "${API_URL}/api/health")"
else
    echo "   ❌ Servidor NÃO está rodando!"
    echo ""
    echo "   Para iniciar o servidor:"
    echo "   cd ${SCRIPT_DIR}/backend"
    echo "   python run.py"
    echo ""
    read -p "   Deseja iniciar o servidor agora? (s/n): " start_server
    if [ "$start_server" = "s" ] || [ "$start_server" = "S" ]; then
        echo "   Iniciando servidor..."
        (cd "${SCRIPT_DIR}/backend" && python3 run.py &)
        sleep 3
        echo "   ✅ Servidor iniciado!"
    fi
fi

echo ""
echo "2️⃣ Testando login com curl..."
RESPONSE=$(curl -s -X POST "${API_URL}/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}')

if echo "$RESPONSE" | grep -q "token"; then
    echo "   ✅ Login funcionando!"
    echo "   Token recebido: $(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['token'][:30]+'...')" 2>/dev/null || echo 'N/A')"
else
    echo "   ❌ Login NÃO está funcionando!"
    echo "   Resposta: $RESPONSE"
    echo ""
    echo "   Se o banco ainda não tem usuários, cadastre-os:"
    echo "   python add_user.py add --username suporte --email suporte@facc10.org.br --sector TI --role mestre"
fi

echo ""
echo "3️⃣ Verificando extensão..."
if [ -f "${SCRIPT_DIR}/extension/manifest.json" ]; then
    echo "   ✅ Arquivos da extensão encontrados"

    # A URL da API é resolvida em tempo de execução (descoberta automática)
    if grep -q "SERVER_CANDIDATES" "${SCRIPT_DIR}/extension/popup/popup.js"; then
        echo "   ✅ Descoberta automática de servidor habilitada"
    else
        echo "   ⚠️ URL da API pode estar errada"
    fi

    # Verificar permissões
    if grep -q "localhost:5011" "${SCRIPT_DIR}/extension/manifest.json"; then
        echo "   ✅ Permissões configuradas"
    else
        echo "   ⚠️ Permissões podem estar faltando"
    fi

    # Verificar fontes empacotadas (a extensão deve funcionar offline)
    if [ -f "${SCRIPT_DIR}/extension/fonts/fonts.css" ]; then
        echo "   ✅ Tipografias locais presentes"
    else
        echo "   ⚠️ Tipografias locais ausentes"
    fi
else
    echo "   ❌ Extensão não encontrada!"
fi

echo ""
echo "4️⃣ Usuários no sistema..."
source venv/bin/activate 2>/dev/null
python3 add_user.py list 2>/dev/null || echo "   ⚠️ Não foi possível listar usuários"

echo ""
echo "============================================================"
echo "Resumo:"
echo "============================================================"
echo ""
echo "Se todos os testes passaram (✅):"
echo "  1. Abra chrome://extensions/"
echo "  2. Recarregue a extensão ArcVault"
echo "  3. Clique no ícone da extensão"
echo "  4. Faça login com suas credenciais"
echo ""
echo "O endereço da API é detectado automaticamente pelo popup."
echo "Para fixar outro servidor: aba Perfil → Servidor."
echo ""
echo "Se algum teste falhou (❌):"
echo "  → Siga as instruções acima"
echo "  → Consulte: info/SOLUCAO_PROBLEMAS.md"
echo ""
echo "============================================================"
