# 🔐 Interface de Troca de Senha - Extensão Chrome

## ✅ Implementado

Agora os usuários podem trocar suas senhas diretamente pela extensão Chrome!

---

## 🎨 Interface

### Aba Perfil

Na aba **Perfil**, o usuário verá:

1. **Informações do Perfil**
   - Avatar com inicial
   - Nome e cargo
   - Email, username, departamento, empresa
   - Último login

2. **Botão "🔐 Trocar Senha"**
   - Abre modal para troca de senha
   - Posicionado acima do botão "Sair da Conta"

3. **Alerta (se necessário)**
   - Se `must_change_password = True`
   - Mostra aviso amarelo: "Você precisa trocar sua senha"

---

## 📋 Modal de Troca de Senha

### Campos do Formulário

1. **Senha Atual ***
   - Campo para digitar a senha atual
   - Botão de mostrar/ocultar senha (ícone de olho)

2. **Nova Senha ***
   - Campo para digitar a nova senha
   - Hint: "Mínimo 6 caracteres"
   - Botão de mostrar/ocultar senha

3. **Confirmar Nova Senha ***
   - Campo para confirmar a nova senha
   - Botão de mostrar/ocultar senha

### Botões

- **Cancelar**: Fecha o modal sem alterar
- **Trocar Senha**: Envia a requisição para trocar a senha

---

## 🔄 Fluxo de Uso

### Para o Usuário

1. **Abrir a extensão**
   - Clicar no ícone do ttpmorp_pass no Chrome

2. **Fazer login**
   - Inserir username e senha

3. **Ir para aba "Perfil"**
   - Clicar na aba "Perfil" na navegação

4. **Clicar em "🔐 Trocar Senha"**
   - Modal de troca de senha abre

5. **Preencher o formulário**
   - Senha Atual: `senha_atual`
   - Nova Senha: `nova_senha_segura`
   - Confirmar Nova Senha: `nova_senha_segura`

6. **Clicar em "Trocar Senha"**
   - Sistema valida os campos
   - Envia requisição para API
   - Mostra mensagem de sucesso

7. **Modal fecha automaticamente**
   - Após 2 segundos
   - Senha já está alterada

---

## ✅ Validações

O sistema verifica:

- ✅ Todos os campos são obrigatórios
- ✅ Nova senha deve ter pelo menos 6 caracteres
- ✅ Nova senha e confirmação devem coincidir
- ✅ Nova senha deve ser diferente da atual
- ✅ Senha atual deve estar correta

---

## 💬 Mensagens de Feedback

### Sucesso
```
✅ Senha alterada com sucesso!
```
- Modal fecha automaticamente após 2 segundos

### Erros

| Erro | Quando aparece |
|------|----------------|
| "Todos os campos são obrigatórios" | Algum campo vazio |
| "A nova senha deve ter pelo menos 6 caracteres" | Senha muito curta |
| "As senhas não coincidem" | Nova senha ≠ confirmação |
| "A nova senha deve ser diferente da atual" | Senhas iguais |
| "Senha atual incorreta" | Senha atual errada |
| "Erro de conexão com o servidor" | Servidor indisponível |

---

## 🎨 Design

### Cores

- **Botão Trocar Senha**: Azul (#4299e1)
- **Botão Cancelar**: Cinza
- **Alerta de Troca**: Amarelo (#fffbeb)
- **Sucesso**: Verde
- **Erro**: Vermelho

### Elementos Visuais

- **Ícone**: 🔐 (cadeado no botão)
- **Alerta**: ⚠️ (aviso amarelo)
- **Olho**: Mostrar/ocultar senha

---

## 🔧 Como Testar

### 1. Resetar senha de um usuário

```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass
source venv/bin/activate

# Resetar senha
python reset_password.py reset --username julia.santos
```

### 2. Fazer login na extensão

- Username: `julia.santos`
- Password: `julia.santos`

### 3. Ver alerta

- Ir para aba "Perfil"
- Ver alerta amarelo: "Você precisa trocar sua senha"

### 4. Trocar senha

- Clicar em "🔐 Trocar Senha"
- Preencher:
  - Senha Atual: `julia.santos`
  - Nova Senha: `MinhaNovaSenha123!`
  - Confirmar: `MinhaNovaSenha123!`
- Clicar em "Trocar Senha"

### 5. Verificar sucesso

- Mensagem: "Senha alterada com sucesso!"
- Modal fecha após 2 segundos
- Fazer login com nova senha

---

## 🛡️ Segurança

### Proteção Implementada

- ✅ **HTTPS ready**: API pode usar HTTPS
- ✅ **Token JWT**: Autenticação via bearer token
- ✅ **Validação client-side**: Verifica antes de enviar
- ✅ **Validação server-side**: API valida novamente
- ✅ **Bcrypt**: Senha criptografada no servidor
- ✅ **Audit log**: Ação registrada no banco

### O que NÃO fazer

- ❌ Não armazenar senhas no localStorage
- ❌ Não enviar senhas sem HTTPS em produção
- ❌ Não permitir senhas fracas (< 6 caracteres)
- ❌ Não reutilizar senhas antigas

---

## 📊 Fluxo Técnico

```
Usuário preenche formulário
    ↓
JavaScript valida campos
    ↓
POST /api/auth/change-password
    ↓
Headers: Authorization: Bearer TOKEN
    ↓
Body: {
  "current_password": "...",
  "new_password": "..."
}
    ↓
Backend verifica senha atual
    ↓
Backend criptografa nova senha (bcrypt)
    ↓
Backend salva no banco
    ↓
Backend registra no audit log
    ↓
Retorna: { "success": true }
    ↓
Frontend mostra sucesso
    ↓
Modal fecha após 2s
```

---

## 🎯 Próximas Melhorias

- [ ] Indicador de força da senha (fraca/média/forte)
- [ ] Verificação de senhas comuns/vazadas
- [ ] Exigir caracteres especiais
- [ ] Histórico de senhas (impedir repetição)
- [ ] Expiração de senha (90 dias)
- [ ] Notificação por email ao trocar senha
- [ ] Autenticação de dois fatores (2FA)

---

## 📝 Arquivos Modificados

| Arquivo | Alteração |
|---------|-----------|
| `popup.html` | Adicionado botão e modal de troca de senha |
| `popup.css` | Estilos do botão, modal e alerta |
| `popup.js` | Funções de troca de senha e validações |

---

## ✅ Checklist de Funcionalidades

- ✅ Botão "Trocar Senha" na aba Perfil
- ✅ Modal com 3 campos de senha
- ✅ Toggle mostrar/ocultar senha
- ✅ Validações de formulário
- ✅ Mensagens de erro e sucesso
- ✅ Alerta para troca obrigatória
- ✅ Integração com API backend
- ✅ Fecha modal após sucesso
- ✅ Loading overlay durante requisição

---

**Dica:** A interface é intuitiva e segue o mesmo padrão visual do restante da extensão!
