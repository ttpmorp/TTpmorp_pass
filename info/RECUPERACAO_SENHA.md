# 🔄 Guia Rápido - Recuperação de Senha

## ❓ Quando um Usuário Esquece a Senha

### Opção 1: Reset Simples (Recomendado)

O admin reseta a senha para o próprio username do usuário.

```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass
source venv/bin/activate

# Resetar senha
python reset_password.py reset --username nome.do.usuario
```

**O que acontece:**
- ✅ Senha volta a ser igual ao username
- ✅ Usuário é forçado a trocar no próximo login
- ✅ Seguro e simples

---

### Opção 2: Senha Temporária Personalizada

O admin define uma senha temporária específica.

```bash
# Definir senha temporária
python reset_password.py set-temp \
  --username nome.do.usuario \
  --password SenhaTemp123!
```

**O que acontece:**
- ✅ Senha definida pelo admin
- ✅ Usuário é forçado a trocar no próximo login
- ✅ Útil para senhas mais complexas

---

### Opção 3: Verificar Quem Precisa Trocar Senha

```bash
# Listar todos os usuários que precisam trocar senha
python reset_password.py list
```

---

## 📋 Fluxo Completo - Passo a Passo

### 1️⃣ Usuário reporta problema
```
Usuário: "Esqueci minha senha!"
```

### 2️⃣ Admin reseta a senha
```bash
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

### 3️⃣ Admin informa ao usuário
```
Admin: "Sua senha foi resetada!"
Admin: "Use seu username como senha: julia.santos"
Admin: "O sistema vai pedir para trocar a senha no primeiro acesso"
```

### 4️⃣ Usuário faz login
```
Username: julia.santos
Password: julia.santos
```

### 5️⃣ Sistema indica que deve trocar senha
```
must_change_password: True
```

### 6️⃣ Usuário troca a senha
```bash
# Via API
curl -X POST http://localhost:5000/api/auth/change-password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "current_password": "julia.santos",
    "new_password": "MinhaNovaSenhaSegura123!"
  }'
```

### 7️⃣ Pronto!
```
✅ Senha alterada com sucesso!
✅ must_change_password: False
```

---

## 🛡️ Segurança

### ✅ O que é seguro:
- Reset só pode ser feito por administradores
- Senha é forçada a trocar no próximo login
- Todas as ações são registradas no audit log
- Senhas são criptografadas com bcrypt

### ⚠️ Boas práticas:
- Sempre informe ao usuário que a senha foi resetada
- Oriente o usuário a trocar a senha imediatamente
- Não compartilhe senhas por email ou chat
- Use senhas temporárias diferentes para cada usuário

---

## 📊 Comandos Rápidos

| Ação | Comando |
|------|---------|
| Resetar senha | `python reset_password.py reset --username USUARIO` |
| Senha temporária | `python reset_password.py set-temp --username USUARIO --password SENHA` |
| Listar pendentes | `python reset_password.py list` |
| Ajuda | `python reset_password.py --help` |

---

## 🔍 Exemplos Reais

### Exemplo 1: Reset Simples
```bash
$ python reset_password.py reset --username viviane.moussa

Senha do usuário 'viviane.moussa' foi resetada!

 Credenciais temporárias:
   Usuário: viviane.moussa
   Senha: viviane.moussa

 IMPORTANTE: O usuário deverá trocar a senha no próximo login!
```

### Exemplo 2: Senha Personalizada
```bash
$ python reset_password.py set-temp \
    --username viviane.moussa \
    --password "Vivi@2024!"

Senha temporária definida para 'viviane.moussa'!

 Credenciais temporárias:
   Usuário: viviane.moussa
   Senha: Vivi@2024!

 IMPORTANTE: O usuário deverá trocar a senha no próximo login!
```

### Exemplo 3: Listar Pendentes
```bash
$ python reset_password.py list

Usuários que precisam definir/trocar senha: 3

================================================================================

ID: 1
   Username: suporte
   Email: suporte@ttpmorp10.org.br
   Department: TI
   Must Change Password: Não
--------------------------------------------------------------------------------

ID: 2
   Username: julia.santos
   Email: julia.santos@ttpmorp10.org.br
   Department: TI
   Must Change Password: Sim
--------------------------------------------------------------------------------
```

---

## 🆘 Troubleshooting

### Problema: Usuário não encontrado
```
Erro: Usuário 'usuario.inexistente' não encontrado!
```
**Solução:** Verifique o username com `python add_user.py list`

### Problema: Senha muito curta
```
Erro: A senha deve ter pelo menos 6 caracteres!
```
**Solução:** Use uma senha com pelo menos 6 caracteres

### Problema: Virtual environment não ativado
```
ModuleNotFoundError: No module named 'flask_cors'
```
**Solução:** Execute `source venv/bin/activate` primeiro

---

## 📝 Notas Importantes

1. **Apenas admins** podem resetar senhas
2. O usuário **DEVE** trocar a senha no próximo login
3. Todas as ações são **registradas no audit log**
4. Senhas resetadas ficam como **username temporariamente**
5. Após troca, a senha é **criptografada com bcrypt**

---

## 🎯 Resumo

| Situação | Solução |
|----------|---------|
| Usuário esqueceu senha | `reset_password.py reset --username USUARIO` |
| Quer senha mais segura | `reset_password.py set-temp --username USUARIO --password SENHA` |
| Verificar pendências | `reset_password.py list` |
| Usuário troca senha | API `/change-password` |

---

**Dica:** Mantenha este guia acessível para consultas rápidas!
