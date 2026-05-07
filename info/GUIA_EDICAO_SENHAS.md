# ✏️ Guia de Edição de Senhas - ttpmorp_pass

## ✅ Funcionalidade Implementada

Agora você pode **editar** qualquer entrada de senha salva no ttpmorp_pass!

---

## 🎯 Como Editar uma Senha

### Passo a Passo:

1. **Abrir a extensão**
   - Clicar no ícone do ttpmorp_pass no Chrome

2. **Fazer login**
   - Inserir suas credenciais

3. **Encontrar a senha**
   - Aba "Senhas"
   - Pesquisar ou navegar na lista

4. **Clicar na entrada**
   - Abre o modal de detalhes

5. **Clicar em "✏️ Editar"**
   - Botão no meio do modal (entre "Preencher" e "Excluir")

6. **Editar os campos**
   - Nome do Site *
   - URL do Site
   - Usuário
   - Senha *
   - Observações

7. **Salvar alterações**
   - Clicar em "Salvar Alterações"
   - Aguardar confirmação

8. **Pronto!**
   - Modal fecha automaticamente
   - Lista é atualizada

---

## 📋 Modal de Edição

### Campos Editáveis:

| Campo | Obrigatório | Descrição |
|-------|-------------|-----------|
| **Nome do Site** | ✅ Sim | Nome do serviço (ex: Gmail, Facebook) |
| **URL do Site** | ❌ Não | Endereço completo (ex: https://gmail.com) |
| **Usuário** | ❌ Não | Username ou email de login |
| **Senha** | ✅ Sim | A senha do serviço |
| **Observações** | ❌ Não | Notas adicionais |

### Botões:

- **Cancelar**: Volta para o modal de detalhes sem salvar
- **Salvar Alterações**: Salva as mudanças e atualiza a lista

---

## 🔄 Fluxo Visual

```
Lista de Senhas
    ↓
Clica em uma entrada
    ↓
┌─────────────────────────────────┐
│  Gmail                      ✕   │
├─────────────────────────────────┤
│  URL: https://gmail.com         │
│  Usuário: joao@gmail.com        │
│  Senha: ••••••••••              │
│                                  │
│  [Preencher] [✏️ Editar] [Excluir]│
└─────────────────────────────────┘
    ↓
Clica em "✏️ Editar"
    ↓
┌─────────────────────────────────┐
│  ✏️ Editar Senha            ✕   │
├─────────────────────────────────┤
│  Nome do Site *                 │
│  [Gmail                   ]     │
│                                  │
│  URL do Site                    │
│  [https://gmail.com       ]     │
│                                  │
│  Usuário                        │
│  [joao@gmail.com          ]     │
│                                  │
│  Senha *                        │
│  [••••••••••        ] 👁️        │
│                                  │
│  Observações                    │
│  [Conta pessoal...        ]     │
│                                  │
│  [Cancelar] [Salvar Alterações] │
└─────────────────────────────────┘
    ↓
Salva
    ↓
✅ Senha atualizada com sucesso!
    ↓
Volta para lista atualizada
```

---

## 💡 Casos de Uso

### 1. **Atualizar senha expirada**
```
Situação: O Facebook pediu para trocar a senha
Ação: Editar entrada do Facebook no ttpmorp_pass
```

### 2. **Corrigir informação errada**
```
Situação: URL digitada incorretamente
Ação: Editar e corrigir a URL
```

### 3. **Adicionar observações**
```
Situação: Quer lembrar qual email usou
Ação: Editar e adicionar nota no campo "Observações"
```

### 4. **Atualizar username**
```
Situação: Trocou de email no serviço
Ação: Editar e atualizar o campo "Usuário"
```

---

## ✅ Validações

O sistema verifica:

- ✅ **Nome do Site** é obrigatório
- ✅ **Senha** é obrigatória
- ✅ Todos os outros campos são opcionais
- ✅ Conexão com servidor está ativa

---

## 🎨 Design

### Botão de Editar:
- **Cor**: Cinza (#718096)
- **Ícone**: ✏️ (lápis)
- **Posição**: Entre "Preencher" e "Excluir"

### Modal de Edição:
- **Título**: "✏️ Editar Senha"
- **Campos**: Pré-preenchidos com dados atuais
- **Feedback**: Mensagens de sucesso/erro

---

## 🔧 Como Funciona Tecnicamente

### 1. **Abrir Modal**
```javascript
openEditPasswordModal()
  ↓
Preenche campos com dados do modal de detalhes
  ↓
Mostra modal de edição
```

### 2. **Salvar**
```javascript
handleEditPassword()
  ↓
Valida campos obrigatórios
  ↓
PUT /api/passwords/{id}
  ↓
Body: {
  "site_name": "Gmail",
  "site_url": "https://gmail.com",
  "username_credential": "joao@gmail.com",
  "password": "senha_criptografada",
  "notes": "Conta pessoal"
}
  ↓
Backend atualiza no banco
  ↓
Recarrega lista de senhas
```

### 3. **Cancelar**
```javascript
closeEditPasswordModalHandler()
  ↓
Fecha modal de edição
  ↓
Reabre modal de detalhes
```

---

## 📊 API Utilizada

### Endpoint:
```
PUT /api/passwords/{password_id}
```

### Headers:
```
Authorization: Bearer {token}
Content-Type: application/json
```

### Body:
```json
{
  "site_name": "Gmail",
  "site_url": "https://gmail.com",
  "username_credential": "joao@gmail.com",
  "password": "nova_senha",
  "notes": "Atualizado em 2024"
}
```

### Respostas:

**Sucesso (200):**
```json
{
  "success": true,
  "message": "Senha atualizada com sucesso"
}
```

**Erro (400/401/404):**
```json
{
  "error": "Descrição do erro"
}
```

---

## 🛡️ Segurança

- ✅ **Autenticação**: Requer token JWT válido
- ✅ **Autorização**: Só pode editar senhas do usuário logado
- ✅ **Criptografia**: Senha é criptografada no backend
- ✅ **Audit Log**: Alteração é registrada
- ✅ **Validação**: Campos obrigatórios verificados

---

## 💬 Mensagens de Feedback

### Sucesso:
```
✅ Senha atualizada com sucesso!
```
- Modal fecha após 1.5 segundos
- Lista é recarregada automaticamente

### Erros:

| Erro | Quando aparece |
|------|----------------|
| "Nome do site e senha são obrigatórios" | Campos vazios |
| "Erro ao atualizar senha" | Erro na API |
| "Erro de conexão com o servidor" | Servidor indisponível |

---

## 🎯 Dicas de Uso

### 1. **Mostrar senha antes de editar**
- No modal de detalhes, clique no ícone 👁️
- Veja a senha atual antes de editar

### 2. **Cancelar sem salvar**
- Clique em "Cancelar"
- Ou clique no ✕ no canto superior
- Volta para o modal de detalhes

### 3. **Editar rapidamente**
- Campos já vêm preenchidos
- Altere apenas o que precisa
- Clique em "Salvar Alterações"

### 4. **Verificar atualização**
- Após salvar, a lista recarrega
- Veja as alterações refletidas

---

## 🔍 Exemplo Prático

### Cenário: Atualizar senha do Gmail

1. **Login no ttpmorp_pass**
   ```
   User: julia.santos
   Pass: julia.santos
   ```

2. **Encontrar entrada do Gmail**
   - Aba "Senhas"
   - Digitar "Gmail" na pesquisa

3. **Abrir detalhes**
   - Clicar na entrada "Gmail"

4. **Editar**
   - Clicar em "✏️ Editar"

5. **Alterar senha**
   ```
   Nome do Site: Gmail
   URL: https://gmail.com
   Usuário: julia.santos@gmail.com
   Senha: NovaSenhaSegura2024!
   Observações: Atualizada em Abril/2024
   ```

6. **Salvar**
   - Clicar em "Salvar Alterações"
   - ✅ Sucesso!

7. **Verificar**
   - Lista recarrega
   - Entrada atualizada

---

## 📝 Arquivos Modificados

| Arquivo | Alteração |
|---------|-----------|
| `popup.html` | Botão editar + modal de edição |
| `popup.css` | Estilo do botão secundário |
| `popup.js` | Funções de edição e validação |

---

## ✅ Checklist de Funcionalidades

- ✅ Botão "✏️ Editar" no modal de detalhes
- ✅ Modal de edição com todos os campos
- ✅ Campos pré-preenchidos com dados atuais
- ✅ Toggle mostrar/ocultar senha
- ✅ Validações de formulário
- ✅ Mensagens de erro e sucesso
- ✅ Integração com API PUT
- ✅ Fecha modal após sucesso
- ✅ Recarrega lista automaticamente
- ✅ Cancelar volta para modal de detalhes

---

## 🎨 Comparação: Adicionar vs Editar

| Ação | Campos | Validação | API |
|------|--------|-----------|-----|
| **Adicionar** | Todos vazios | Nome + Senha | POST |
| **Editar** | Pré-preenchidos | Nome + Senha | PUT |

---

## 🚀 Próximas Melhorias

- [ ] Histórico de alterações (quem mudou o quê)
- [ ] Comparação antes/depois
- [ ] Desfazer última edição
- [ ] Edição em lote (múltiplas senhas)
- [ ] Importar/exportar entradas

---

**Dica:** Use a edição para manter suas senhas sempre atualizadas! 🔄
