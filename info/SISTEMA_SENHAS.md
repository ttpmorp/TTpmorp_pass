# 🔐 Sistema de Senhas - ttpmorp_pass

## ✅ Funcionalidades Implementadas

### 1. **Coluna de Senha Criptografada**
- Adicionada coluna `password_hash` no banco de dados
- Senhas criptografadas com **bcrypt** (hash seguro)
- Coluna `must_change_password` para forçar troca no primeiro acesso

### 2. **Troca de Senha**
API para usuários trocarem suas senhas de forma segura.

### 3. **Recuperação de Senha**
Quando o usuário esquece a senha, o administrador pode:
- Resetar a senha (volta para o username)
- Definir uma senha temporária personalizada

---

## 🔧 Como Funciona

### Banco de Dados

O modelo `User` agora tem:
```python
password_hash = db.Column(db.String(255), nullable=True)
must_change_password = db.Column(db.Boolean, default=True)
```

### Métodos do Modelo User

```python
# Definir senha (criptografa automaticamente)
user.set_password('nova_senha')

# Verificar senha
if user.check_password('senha_digitada'):
    # Senha correta
```

---

## 🔄 Recuperação de Senha (Quando Usuário Esquece)

### Método 1: Reset via CLI (Mais Fácil)

#### Resetar senha para username:
```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass
source venv/bin/activate

# Resetar - senha volta a ser igual ao username
python reset_password.py reset --username julia.santos
```

**Saída:**
```
Senha do usuário 'julia.santos' foi resetada!

 Credenciais temporárias:
   Usuário: julia.santos
   Senha: julia.santos

 IMPORTANTE: O usuário deverá trocar a senha no próximo login!
```

#### Definir senha temporária personalizada:
```bash
# Definir uma senha temporária específica
python reset_password.py set-temp --username julia.santos --password Temp2024!
```

**Saída:**
```
Senha temporária definida para 'julia.santos'!

 Credenciais temporárias:
   Usuário: julia.santos
   Senha: Temp2024!

 IMPORTANTE: O usuário deverá trocar a senha no próximo login!
```

#### Listar usuários que precisam trocar senha:
```bash
python reset_password.py list
```

### Método 2: Via API

#### Resetar senha (Admin):
```bash
# 1. Admin faz login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"suporte","password":"suporte"}'

# Copie o token

# 2. Resetar senha do usuário
# Para resetar para username:
curl -X POST http://localhost:5000/api/auth/reset-password/3 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

**Resposta:**
```json
{
  "success": true,
  "message": "Senha do usuário julia.santos foi resetada",
  "temporary_password": "julia.santos",
  "note": "O usuário deverá trocar a senha no próximo login"
}
```

#### Definir senha temporária (Admin):
```bash
# Definir uma senha específica
curl -X POST http://localhost:5000/api/auth/set-temporary-password/3 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{"temporary_password": "Temp2024!"}'
```

**Resposta:**
```json
{
  "success": true,
  "message": "Senha temporária definida para julia.santos",
  "note": "O usuário deverá trocar a senha no próximo login"
}
```

### Fluxo Completo de Recuperação

1. **Usuário esquece a senha**
   - Entra em contato com o administrador

2. **Admin reseta a senha**
   ```bash
   python reset_password.py reset --username usuario.esqueceu
   ```

3. **Admin informa ao usuário**
   - "Sua senha foi resetada"
   - "Use seu username como senha temporária"
   - "Troque a senha no primeiro login"

4. **Usuário faz login**
   - Username: `usuario.esqueceu`
   - Senha: `usuario.esqueceu`

5. **Usuário troca a senha**
   - Usa API `/change-password`
   - Define nova senha segura

---

## 📡 API de Troca de Senha

### Endpoint
```
POST /api/auth/change-password
```

### Headers
```
Authorization: Bearer <token>
Content-Type: application/json
```

### Corpo da Requisição
```json
{
  "current_password": "senha_atual",
  "new_password": "nova_senha"
}
```

### Exemplo com curl
```bash
# 1. Fazer login para obter o token
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'

# 2. Usar o token para trocar a senha
curl -X POST http://localhost:5000/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{
    "current_password": "julia.santos",
    "new_password": "minha_nova_senha_segura"
  }'
```

### Respostas

**Sucesso (200):**
```json
{
  "success": true,
  "message": "Senha alterada com sucesso"
}
```

**Erro - Senha atual incorreta (401):**
```json
{
  "error": "Senha atual incorreta"
}
```

**Erro - Nova senha muito curta (400):**
```json
{
  "error": "A nova senha deve ter pelo menos 6 caracteres"
}
```

---

## 🔐 Sistema de Autenticação

### Como Funciona o Login

1. **Usuários com hash de senha:**
   - Verificação usando bcrypt
   - Mais seguro

2. **Usuários antigos sem hash (fallback):**
   - Admin: pode usar `admin123`
   - Outros: podem usar o username como senha
   - Após primeira troca de senha, passa a usar bcrypt

### Exemplo de Login

```bash
# Admin
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"suporte","password":"suporte"}'

# Usuário normal (primeiro acesso)
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'
```

---

## 🚀 Fluxo de Uso

### Para o Usuário

1. **Primeiro Acesso:**
   - Login com username como senha
   - Sistema indica que deve trocar a senha
   - Acessa endpoint `/change-password`
   - Define nova senha segura

2. **Acessos Seguintes:**
   - Login com a nova senha (criptografada com bcrypt)
   - Sistema verifica hash automaticamente

### Para o Administrador

1. **Criar novo usuário:**
```bash
python add_user.py add \
  --username novo.usuario \
  --email novo@empresa.com \
  --department "TI"
```

2. **Usuário faz primeiro login:**
   - Username como senha inicial
   - Troca para senha pessoal

---

## 🛡️ Segurança

### Bcrypt - Hash de Senhas

- **Salt automático**: Cada senha tem salt único
- **Iterações**: 12 rounds por padrão
- **Seguro**: Resistente a ataques de força bruta
- **One-way**: Não é possível reverter o hash

### Validações

- ✅ Senha mínima: 6 caracteres
- ✅ Verificação de senha atual
- ✅ Hash automático ao definir senha
- ✅ Fallback para usuários legados

---

## 📊 Migração do Banco de Dados

O sistema adiciona automaticamente as colunas necessárias:

```bash
# Ao iniciar o servidor, automaticamente:
# 1. Verifica se colunas existem
# 2. Adiciona se não existirem
# 3. Mantém dados existentes
```

### Migração Manual (se necessário)

```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass
source venv/bin/activate
python migrate_db.py
```

---

## 🎯 Próximos Passos (Melhorias Futuras)

- [ ] Interface na extensão para troca de senha
- [ ] Forçar troca de senha no primeiro login
- [ ] Política de complexidade de senha
- [ ] Expiração de senha (90 dias)
- [ ] Histórico de senhas (impedir repetição)
- [ ] Recuperação de senha por email
- [ ] Autenticação de dois fatores (2FA)

---

## 📝 Exemplo Completo

### 1. Usuário faz login pela primeira vez
```bash
LOGIN=$(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}')

TOKEN=$(echo $LOGIN | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")
```

### 2. Troca a senha
```bash
curl -X POST http://localhost:5000/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "current_password": "julia.santos",
    "new_password": "MinhaSenhaSegura123!"
  }'
```

### 3. Faz login com a nova senha
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"MinhaSenhaSegura123!"}'
```

---

## ✅ Status

- ✅ Coluna `password_hash` adicionada
- ✅ Coluna `must_change_password` adicionada
- ✅ Método `set_password()` implementado
- ✅ Método `check_password()` implementado
- ✅ API `/change-password` criada
- ✅ Autenticação com bcrypt funcionando
- ✅ Fallback para usuários legados
- ✅ Migração automática do banco
