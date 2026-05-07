# 🔐 ttpmorp_pass - Guia de Gerenciamento de Usuários

## Métodos para Adicionar Usuários

Você tem **2 opções** para adicionar usuários:

---

## 📝 Opção 1: Via Linha de Comando (Script)

### Adicionar um Usuário Comum

```bash
cd /home/ttpmorp/Documents/Python/ttpmorp_pass

python add_user.py add \
  --username joao.silva \
  --email joao.silva@empresa.com \
  --department "TI" \
  --employee-id "EMP001"
```

### Adicionar um Administrador

```bash
python add_user.py add \
  --username admin2 \
  --email admin2@empresa.com \
  --role admin \
  --department "TI"
```

### Listar Todos os Usuários

```bash
python add_user.py list
```

### Excluir um Usuário

```bash
python add_user.py delete --id 2
```

### Ajuda Completa

```bash
python add_user.py --help
```

---

## 🌐 Opção 2: Via API (Requer Autenticação de Admin)

### 1. Fazer Login como Admin

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Guarde o `token` retornado.

### 2. Criar Novo Usuário

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{
    "username": "joao.silva",
    "email": "joao.silva@empresa.com",
    "employee_id": "EMP001",
    "department": "TI",
    "role": "user"
  }'
```

### 3. Listar Todos os Usuários

```bash
curl http://localhost:5000/api/auth/users \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### 4. Atualizar um Usuário

```bash
curl -X PUT http://localhost:5000/api/auth/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{
    "department": "RH",
    "role": "admin"
  }'
```

### 5. Excluir um Usuário

```bash
curl -X DELETE http://localhost:5000/api/auth/users/2 \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

---

## 📋 Campos do Usuário

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|-----------|
| `username` | string | ✅ | Nome de usuário único |
| `email` | string | ✅ | Email único do usuário |
| `employee_id` | string | ❌ | ID do funcionário |
| `department` | string | ❌ | Departamento |
| `role` | string | ❌ | 'user' ou 'admin' (padrão: 'user') |
| `is_active` | boolean | ❌ | Status ativo/inativo (padrão: true) |

---

## 🔐 Sistema de Autenticação

### Como Funciona o Login

Atualmente, o sistema usa **autenticação simples**:
- Usuário `admin` pode fazer login com senha `admin123`
- Novos usuários podem fazer login usando o **username como senha** inicial

### Exemplo de Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"julia.santos","password":"julia.santos"}'
```

### ⚠️ IMPORTANTE: Segurança

O sistema atual é **simplificado** para desenvolvimento. Para produção, você deve:

1. **Implementar hash de senhas** (bcrypt, argon2)
2. **Adicionar rota de alteração de senha**
3. **Implementar recuperação de senha**
4. **Adicionar 2FA (autenticação de dois fatores)**
5. **Integrar com LDAP/Active Directory** (já preparado no código)

---

## 👥 Exemplo Completo

### Cenário: Adicionar 3 novos funcionários

```bash
#!/bin/bash

# 1. Usuário do Financeiro
python add_user.py add \
  --username maria.santos \
  --email maria.santos@ttpmorp10.org.br \
  --department "Financeiro" \
  --employee-id "FIN001"

# 2. Usuário do RH
python add_user.py add \
  --username carmen.lucia \
  --email carmen.lucia@ttpmorp10.org.br \
  --department "RH" \
  --employee-id "RH001"

# 3. Administrador do TI
python add_user.py add \
  --username pedro.tech \
  --email pedro.tech@ttpmorp10.org.br \
  --department "TI" \
  --employee-id "TI001" \
  --role admin

# 4. Listar todos para verificar
python add_user.py list
```

---

## 🔍 Permissões

### Usuário Comum (`role: user`)
- ✅ Fazer login
- ✅ Gerenciar suas próprias senhas
- ❌ Criar/editar outros usuários
- ❌ Ver lista de usuários

### Administrador (`role: admin`)
- ✅ Todas as permissões de usuário comum
- ✅ Criar novos usuários
- ✅ Editar usuários existentes
- ✅ Excluir usuários
- ✅ Listar todos os usuários
- ✅ Ver logs de auditoria

---

## 🛡️ Boas Práticas

1. **Sempre use emails corporativos**
2. **Documente os IDs de funcionários**
3. **Defina departamentos corretamente**
4. **Limite o número de admins**
5. **Desative usuários que saíram da empresa**
6. **Monitore os logs de auditoria**

---

## 📊 Logs de Auditoria

Todas as ações de gerenciamento de usuários são registradas:
- Criação de usuário
- Atualização de usuário
- Exclusão de usuário
- Tentativas de login
- Acessos a senhas

Para ver os logs, acesse via API (requer admin):
```bash
curl http://localhost:5000/api/audit/logs \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

---

## ❓ Troubleshooting

### "Usuário já existe"
O username ou email já está cadastrado. Use outro ou atualize o existente.

### "Apenas administradores podem criar usuários"
Você precisa usar um token de admin para acessar as rotas de gerenciamento.

### Usuário não consegue fazer login
Verifique se:
1. O usuário está ativo (`is_active: true`)
2. A senha está correta (inicialmente é igual ao username)
3. O backend está rodando

---

## 🚀 Próximos Passos (Melhorias Futuras)

- [ ] Implementar hash de senhas com bcrypt
- [ ] Adicionar rota de mudança de senha
- [ ] Implementar forgot password via email
- [ ] Adicionar 2FA (Google Authenticator)
- [ ] Integração completa com LDAP/AD
- [ ] Interface web de administração
- [ ] Importação em massa de usuários (CSV)
- [ ] Expiração de senha automática
