#!/bin/bash
# Script de Verificação do ttpmorp_pass

echo "============================================================"
echo "ttpmorp_pass - Verificação do Sistema"
echo "============================================================"
echo ""

# Verificar se o servidor está rodando
echo "1️⃣ Verificando servidor Flask..."
if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
    echo "   ✅ Servidor está rodando!"
else
    # Tentar outra rota
    if curl -s http://localhost:5000/ > /dev/null 2>&1; then
        echo "   ✅ Servidor está rodando!"
    else
        echo "   ❌ Servidor NÃO está rodando!"
        echo ""
        echo "   Para iniciar o servidor:"
        echo "   cd /home/ttpmorp/Documents/Python/ttpmorp_pass/backend"
        echo "   python run.py"
        echo ""
        read -p "Deseja iniciar o servidor agora? (s/n): " start_server
        if [ "$start_server" = "s" ] || [ "$start_server" = "S" ]; then
            echo "   Iniciando servidor..."
            cd /home/ttpmorp/Documents/Python/ttpmorp_pass/backend
            python run.py &
            sleep 3
            echo "   ✅ Servidor iniciado!"
        fi
    fi
fi

echo ""
echo "2️⃣ Testando login com curl..."
RESPONSE=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}')

if echo "$RESPONSE" | grep -q "token"; then
    echo "   ✅ Login funcionando!"
    echo "   Token recebido: $(echo $RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['token'][:30]+'...')" 2>/dev/null || echo 'N/A')"
else
    echo "   ❌ Login NÃO está funcionando!"
    echo "   Resposta: $RESPONSE"
fi

echo ""
echo "3️⃣ Verificando extensão..."
if [ -f "/home/ttpmorp/Documents/Python/ttpmorp_pass/extension/manifest.json" ]; then
    echo "   ✅ Arquivos da extensão encontrados"
    
    # Verificar URL da API
    if grep -q "127.0.0.1:5000" /home/ttpmorp/Documents/Python/ttpmorp_pass/extension/popup/popup.js; then
        echo "   ✅ URL da API configurada corretamente"
    else
        echo "   ⚠️ URL da API pode estar errada"
    fi
    
    # Verificar permissões
    if grep -q "127.0.0.1:5000" /home/ttpmorp/Documents/Python/ttpmorp_pass/extension/manifest.json; then
        echo "   ✅ Permissões configuradas"
    else
        echo "   ⚠️ Permissões podem estar faltando"
    fi
else
    echo "   ❌ Extensão não encontrada!"
fi

echo ""
echo "4️⃣ Usuários no sistema..."
cd /home/ttpmorp/Documents/Python/ttpmorp_pass
source venv/bin/activate 2>/dev/null
python add_user.py list 2>/dev/null || echo "   ⚠️ Não foi possível listar usuários"

echo ""
echo "============================================================"
echo "Resumo:"
echo "============================================================"
echo ""
echo "Se todos os testes passaram (✅):"
echo "  1. Abra chrome://extensions/"
echo "  2. Recarregue a extensão ttpmorp_pass"
echo "  3. Clique no ícone da extensão"
echo "  4. Faça login com suas credenciais"
echo ""
echo "Se algum teste falhou (❌):"
echo "  → Siga as instruções acima"
echo "  → Consulte: SOLUCAO_PROBLEMAS.md"
echo ""
echo "============================================================"
