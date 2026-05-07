# 🔧 Solução de Problemas - "Failed to fetch"

## ❌ Problema
A extensão mostra erro "Failed to fetch" ao tentar fazer login, mesmo com a senha correta.

---

## ✅ Soluções

### 1️⃣ **Verificar se o Servidor Está Rodando**

O servidor Flask PRECISA estar rodando para a extensão funcionar.

#### Verificar:
```bash
ps aux | grep "python run.py" | grep -v grep
```

#### Se NÃO estiver rodando, iniciar:
```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass/backend
python run.py
```

**Deve aparecer:**
```
Iniciando API ttpmorp_pass em 0.0.0.0:5000
 * Running on http://127.0.0.1:5000
```

---

### 2️⃣ **Testar o Servidor Manualmente**

Abra um terminal e teste:

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'
```

**Se funcionar (retorno JSON com token):**
- ✅ Servidor está OK
- ❌ Problema é na extensão

**Se NÃO funcionar:**
- ❌ Servidor não está rodando ou com erro
- Siga o passo 1

---

### 3️⃣ **Recarregar a Extensão no Chrome**

Após modificar arquivos da extensão, você DEVE recarregar:

1. Abra `chrome://extensions/`
2. Encontre a extensão **ttpmorp_pass**
3. Clique no botão **⟳ Recarregar** (ícone de refresh)
4. Feche e abra a extensão novamente

---

### 4️⃣ **Verificar Permissões da Extensão**

A extensão precisa de permissão para acessar `http://127.0.0.1:5000`

#### No arquivo `manifest.json`:
```json
"host_permissions": [
  "http://127.0.0.1:5000/*",
  "http://localhost:5000/*"
]
```

**Se alterou o manifest.json:**
1. Recarregue a extensão (passo 3)
2. Pode precisar remover e readicionar a extensão

---

### 5️⃣ **Verificar URL da API no popup.js**

A URL deve estar correta:

```javascript
// Deve estar assim:
let API_BASE_URL = 'http://127.0.0.1:5000/api';
```

**Verifique no arquivo:**
`extension/popup/popup.js` - linha 4

---

### 6️⃣ **Testar com Show Preview (NÃO RECOMENDADO)**

⚠️ **IMPORTANTE:** A extensão Chrome NÃO funciona no Show Preview do editor!

O Show Preview abre em um navegador normal que:
- ❌ Não tem APIs do Chrome
- ❌ Não tem permissões da extensão
- ❌ Não pode fazer requisições externas

**Solução:** Use apenas no Chrome com a extensão instalada!

---

### 7️⃣ **Reinstalar a Extensão**

Se nada funcionar:

1. **Remover extensão:**
   - `chrome://extensions/`
   - Clique em **Remover** no ttpmorp_pass

2. **Reinstalar:**
   - Clique em **Carregar sem compactação**
   - Selecione a pasta: `/home/ttpmorp/Documents/Python/ttpmorp_pass/extension`

3. **Recarregar:**
   - Clique no ícone da extensão
   - Tente fazer login novamente

---

## 🎯 Checklist Rápido

- [ ] Servidor Flask está rodando? (`python run.py`)
- [ ] Servidor responde no browser? (`http://localhost:5000`)
- [ ] Teste com curl funcionou?
- [ ] Extensão foi recarregada? (`chrome://extensions/`)
- [ ] URL no popup.js está correta?
- [ ] Não está usando Show Preview?
- [ ] Permissões no manifest.json estão corretas?

---

## 🔍 Debug Passo a Passo

### 1. Abrir Console da Extensão

1. Clique com botão direito no ícone da extensão
2. Selecione **Inspecionar popup**
3. Abra a aba **Console**
4. Tente fazer login
5. Veja o erro detalhado

### 2. Erros Comuns

| Erro | Causa | Solução |
|------|-------|---------|
| "Failed to fetch" | Servidor não está rodando | Iniciar `python run.py` |
| "Failed to fetch" | URL errada | Verificar popup.js linha 4 |
| "Failed to fetch" | Sem permissão | Recarregar extensão |
| "404 Not Found" | Rota errada | Verificar API_BASE_URL |
| "401 Unauthorized" | Senha errada | Verificar credenciais |
| "CORS error" | CORS não configurado | Backend já tem CORS |

---

## 🚀 Solução Mais Comum

**90% das vezes o problema é:**

### O servidor NÃO está rodando!

#### Solução:
```bash
# Terminal 1 - Iniciar servidor
cd /home/ttpmorp/Documents/Python/ttpmorp_pass/backend
python run.py

# Terminal 2 - Testar
curl http://localhost:5000/api/auth/login \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'

# Se funcionar, usar a extensão normalmente
```

---

## 📞 Ainda com Problemas?

### Coletar Informações:

1. **Testar servidor:**
```bash
curl -v http://localhost:5000/api/auth/login \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'
```

2. **Verificar logs do servidor:**
- Olhe o terminal onde rodou `python run.py`
- Veja se há erros quando tenta login

3. **Verificar console da extensão:**
- Inspecionar popup
- Aba Console
- Tirar screenshot do erro

4. **Informar:**
- O servidor está rodando?
- O curl funcionou?
- Qual erro aparece no console?

---

## 💡 Dica Importante

**Mantenha o servidor rodando SEMPRE que usar a extensão!**

O servidor Flask é o backend que processa todas as requisições da extensão. Sem ele, nada funciona.

```bash
# Abra um terminal e deixe rodando:
cd /home/ttpmorp/Documents/Python/ttpmorp_pass/backend
python run.py

# NÃO FECHE ESTE TERMINAL enquanto usar a extensão!
```

---

## ✅ Teste Final

Se tudo estiver correto:

1. ✅ Servidor rodando em `http://127.0.0.1:5000`
2. ✅ Extensão recarregada
3. ✅ Credenciais corretas

**Deve funcionar!**

```
Login: julia.santos
Senha: julia.santos
(ou a senha que você definiu)
```

---

**Lembre-se:** O servidor PRECISA estar rodando para a extensão funcionar! 🚀