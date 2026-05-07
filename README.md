# TTpmorp_pass - Gerenciador de Senhas Empresarial

O ttpmorp_pass é um gerenciador de senhas seguro e corporativo com suporte a extensão Chrome, projetado para organizações que precisam gerenciar e compartilhar credenciais de forma segura.

<img width="1920" height="1080" alt="Design sem nome" src="https://github.com/user-attachments/assets/226d9286-b120-4550-9df2-8dcfac1a88b3" />

## Funcionalidades

- **Armazenamento Seguro**: Criptografia AES-256 para todas as senhas
- **Extensão Chrome**: Acesso fácil e funcionalidade de preenchimento automático
- **Integração com Active Directory**: Suporte a autenticação SSO
- **Registro de Auditoria**: Rastreie todos os acessos e modificações de senhas
- **Gerador de Senhas**: Crie senhas fortes e seguras
- **Acesso Baseado em Funções**: Papéis de administrador e usuário
- **Design API-First**: API RESTful para integrações

## Arquitetura

```
┌─────────────────┐     HTTPS/JSON      ┌─────────────────┐
│  Chrome         │ ◄─────────────────► │  Flask API      │
│  Extension      │                     │  (Python)       │
└─────────────────┘                     └────────┬────────┘
                                                 │
                    ┌────────────────────────────┼────────────────────────────┐
                    │                            │                            │
                    ▼                            ▼                            ▼
            ┌──────────────┐            ┌──────────────┐            ┌──────────────┐
            │   MySQL      │            │   LDAP/AD    │            │  Audit Logs  │
            │  Database    │            │   Auth       │            │              │
            └──────────────┘            └──────────────┘            └──────────────┘
```

## Início Rápido

### Pré-requisitos

- Python 3.8+
- MySQL 5.7+
- Navegador Chrome
- (Opcional) Servidor Active Directory/LDAP

### Instalação

1. Clone ou baixe o repositório:
```bash
cd ttpmorp_pass
```

2. Execute o script de instalação:
```bash
chmod +x install.sh
./install.sh
```

3. Configure o banco de dados:
```bash
mysql -u root -p < database/schema.sql
```

4. Configure as variáveis de ambiente:
```bash
cp backend/.env.example backend/.env
# Edite backend/.env com suas configurações
```

5. Inicie o servidor:
```bash
source venv/bin/activate
python backend/run.py
```

6. Instale a extensão no Chrome:
   - Abra o Chrome e navegue até `chrome://extensions/`
   - Ative o "Modo de desenvolvedor"
   - Clique em "Carregar sem compactação"
   - Selecione a pasta `extension`

### Login Padrão

- **Usuário**: admin
- **Senha**: admin123

**Importante**: Altere a senha padrão após o primeiro login!

## Endpoints da API

### Autenticação
- `POST /api/auth/login` - Autenticar usuário
- `POST /api/auth/logout` - Deslogar usuário
- `GET /api/auth/verify` - Verificar token
- `GET /api/auth/me` - Obter usuário atual

### Senhas
- `GET /api/passwords/` - Listar todas as senhas
- `POST /api/passwords/` - Criar nova senha
- `GET /api/passwords/<id>` - Obter senha específica
- `PUT /api/passwords/<id>` - Atualizar senha
- `DELETE /api/passwords/<id>` - Excluir senha
- `GET /api/passwords/generate` - Gerar senha segura

### Auditoria
- `GET /api/audit/logs` - Obter logs de auditoria
- `GET /api/audit/my-logs` - Obter logs do usuário atual
- `GET /api/audit/stats` - Obter estatísticas (somente admin)

## Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|---------|
| `SECRET_KEY` | Chave secreta do Flask | Obrigatório |
| `DATABASE_URL` | String de conexão MySQL | Obrigatório |
| `ENCRYPTION_KEY` | Chave de criptografia AES-256 | Obrigatório |
| `LDAP_SERVER` | Endereço do servidor LDAP | Opcional |
| `LDAP_PORT` | Porta LDAP | 389 |
| `LDAP_BASE_DN` | DN base para LDAP | Obrigatório para LDAP |
| `JWT_EXPIRATION_HOURS` | Expiração do token | 24 |

### Configuração LDAP/Active Directory

Para habilitar a autenticação AD, defina estas variáveis de ambiente:

```bash
LDAP_SERVER=ldap://seu-servidor-ad.empresa.com
LDAP_PORT=389
LDAP_BASE_DN=DC=empresa,DC=com
LDAP_USE_SSL=false
```

## Considerações de Segurança

1. **HTTPS**: Sempre use HTTPS em produção
2. **Chave de Criptografia**: Mantenha a `ENCRYPTION_KEY` segura e faça backup
3. **Banco de Dados**: Use senhas fortes e restrinja o acesso ao banco de dados
4. **LDAP**: Use SSL/TLS para conexões LDAP
5. **CORS**: Configure o CORS corretamente para seu domínio
6. **Rate Limiting**: Habilitado por padrão para prevenir brute force

## Desenvolvimento

### Estrutura do Projeto

```
ttpmorp_pass/
├── backend/           # API Flask
│   ├── app/
│   │   ├── models/    # Modelos do banco de dados
│   │   ├── routes/    # Rotas da API
│   │   ├── services/  # Lógica de negócio
│   │   └── utils/     # Utilitários
│   ├── requirements.txt
│   └── run.py
├── extension/         # Extensão Chrome
│   ├── popup/         # Interface do popup
│   ├── background/    # Service worker
│   ├── content/       # Content scripts
│   └── icons/         # Ícones da extensão
├── database/          # Schema do banco de dados
└── docs/             # Documentação
```

### Executar Testes

```bash
cd backend
pytest tests/
```

## Licença



## Suporte


