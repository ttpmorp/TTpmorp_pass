# ArcVault — Cofre Corporativo de Credenciais

> **ArcVault** · Gerenciador de credenciais organizado por **setores**, com controle de acesso baseado em papéis e criptografia AES-256.
>
> *Dark Tech · Cybersecurity · Premium Corporate*

Extensão Chrome + API Flask, com interface escura elegante, acentos em azul e ciano e tipografia técnica.

---

## Identidade Visual

### Paleta

| Cor | Hex | Uso |
|-----|-----|-----|
| Midnight Navy | `#0B1220` | Fundo principal |
| Deep Steel | `#14243A` | Cards e painéis |
| Arc Blue | `#1677FF` | Cor principal |
| Energy Cyan | `#00D4FF` | Destaques e energia |
| Quantum Purple | `#8B5CF6` | Detalhes especiais |
| Cloud White | `#E6EDF7` | Textos principais |

### Tipografia

| Aplicação | Fonte | Arquivo |
|-----------|-------|---------|
| Logo | Orbitron | `extension/fonts/Orbitron-500.woff2` |
| Títulos | Space Grotesk | `extension/fonts/SpaceGrotesk-500.woff2` |
| Textos | Inter | `extension/fonts/Inter-400.woff2` |
| Dados técnicos | JetBrains Mono | `extension/fonts/JetBrainsMono-400.woff2` |

As fontes são **empacotadas localmente** em `extension/fonts/`, então a extensão funciona 100% offline e em redes corporativas restritas.

### Princípios

- Fundo escuro e elegante, sem excesso de efeitos
- Elementos luminosos em azul e ciano
- Ícones geométricos e minimalistas (SVG inline, traço 1.75)
- Aparência de software corporativo premium
- Grade técnica sutil + brilhos radiais, sem ruído visual

---

## Funcionalidades

- **Criptografia AES-256** (Fernet + PBKDF2) para todas as senhas armazenadas
- **Organização por setores** — cada setor tem seu próprio cofre
- **4 papéis de acesso**: `viewer`, `admin`, `superadmin`, `mestre`
- **Acesso multi-setor** — um usuário pode ver credenciais de múltiplos setores
- **Extensão Chrome** com preenchimento automático e gerenciamento
- **Registro de auditoria** de todas as ações
- **Gerador de senhas** seguras (`crypto.getRandomValues`)
- **Suporte LDAP/AD** para autenticação SSO
- **Status de conexão** ao vivo no cabeçalho (PROTEGIDO / OFFLINE)

## Papéis de Acesso

| Papel | Descrição |
|-------|-----------|
| `viewer` | Visualiza senhas do seu setor |
| `admin` | CRUD de senhas no setor + resetar senhas de usuários |
| `superadmin` | Acesso ao setor pessoal + senhas do TI (via compartilhamento). Não cria superadmins |
| `mestre` | Dono do setor TI. Cria superadmins. Acesso total |

## Arquitetura

```
┌──────────────────────┐     HTTPS/JSON     ┌──────────────────────┐
│  Chrome Extension    │ ◄─────────────────► │  Flask API (Python)  │
│  (popup + background)│                     │  porta 5011          │
└──────────────────────┘                     └───────┬──────────────┘
                                                      │
                                          ┌──────────┴──────────┐
                                          │   SQLite / MySQL     │
                                          │   LDAP (opcional)    │
                                          └─────────────────────┘
```

## Modelo de Dados

```
sectors ──┬── users         (sector_id FK)
          ├── passwords     (sector_id FK)
          └── user_sector_access  (acesso extra a setores)

users ──┬── sessions
        └── audit_logs
```

---

## Início Rápido

### Pré-requisitos
- Python 3.8+
- Navegador Chrome

### Instalação

```bash
cd ArcVault
python -m venv venv
# Windows: venv\Scripts\activate
# Linux:   source venv/bin/activate
pip install -r backend/requirements.txt

# Iniciar servidor
cd backend
python run.py
# Servidor em http://localhost:5011
```

### Extensão Chrome
1. Abra `chrome://extensions/`
2. Ative "Modo de desenvolvedor"
3. "Carregar sem compactação" → selecione a pasta `extension`

### Endereço do servidor

A extensão **descobre o endereço da API automaticamente** ao abrir o popup: ela sonda
`/api/health` nos candidatos abaixo e usa o primeiro que responder, memorizando o
resultado em `chrome.storage.local`.

| Ordem | Endereço | Quando usar |
|-------|----------|-------------|
| 1 | Configurado no popup (aba **Perfil → Servidor**) | Sempre que o servidor estiver em outro lugar |
| 2 | `http://localhost:5011` | API rodando na mesma máquina |
| 3 | `http://127.0.0.1:5011` | idem (fallback IPv4 literal) |
| 4 | `http://200.20.100.111:5011` | API em outra máquina da rede local |
| 5 | `http://200.20.100.25:5011` | endereço antigo do servidor |

> **Por que isso importa:** o IP do servidor estava fixo no código (`200.20.100.25`),
> que não existe mais na rede — o popup falhava com `Failed to fetch`. Com a
> descoberta automática + o campo **Servidor** na aba Perfil, uma troca de DHCP
> não quebra mais a extensão.

Se o popup mostrar **OFFLINE**, abra **Perfil → Servidor**, informe o endereço correto
e clique no botão de confirmação. O chip do cabeçalho passa a **PROTEGIDO** quando a
API responde.

### Login Padrão

| Usuário | Senha | Papel |
|---------|-------|-------|
| `suporte` | `suporte` | mestre (dono do TI) |
| `julia.santos` | `julia.santos` | superadmin |
| `fernando.rangel` | `fernando.rangel` | admin (Financeiro) |
| `pedro.mesquita` | `pedro.mesquita` | viewer (Financeiro) |

**Altere a senha após o primeiro login!**

---

## Endpoints da API

### Autenticação
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/me` | Dados do usuário logado |
| POST | `/api/auth/register` | Criar usuário (só mestre/superadmin) |
| GET | `/api/auth/users` | Listar usuários |
| PUT | `/api/auth/users/<id>` | Atualizar usuário |
| DELETE | `/api/auth/users/<id>` | Excluir usuário |
| POST | `/api/auth/reset-password/<id>` | Resetar senha |
| POST | `/api/auth/set-temporary-password/<id>` | Definir senha temporária |

### Acesso Multi-Setor
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/auth/sector-access` | Listar acessos extras |
| POST | `/api/auth/sector-access` | Conceder acesso extra |
| DELETE | `/api/auth/sector-access/<id>` | Revogar acesso extra |

### Senhas (escopadas por setor)
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/passwords/` | Listar senhas (setor + extras) |
| POST | `/api/passwords/` | Criar senha (admin+) |
| GET | `/api/passwords/<id>` | Ver senha + descriptografar |
| PUT | `/api/passwords/<id>` | Atualizar senha (admin+) |
| DELETE | `/api/passwords/<id>` | Excluir senha (admin+) |

### Auditoria e Saúde
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/audit/logs` | Logs do setor |
| GET | `/api/audit/stats` | Estatísticas |
| GET | `/api/health` | Health check (usado pelo status do popup) |

### Setores
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/sectors/` | Listar setores |
| POST | `/api/sectors/` | Criar setor (admin+) |

---

## Estrutura do Projeto

```
ArcVault/
├── backend/
│   ├── app/
│   │   ├── models/        # User, Password, Sector, AuditLog, SectorAccess
│   │   ├── routes/        # auth, passwords, sectors, audit
│   │   ├── services/      # auth_service, crypto
│   │   ├── utils/         # decorators (require_auth, require_admin, require_mestre)
│   │   └── __init__.py    # factory + migrations automáticas
│   ├── instance/          # Banco SQLite (dev)
│   └── run.py
├── extension/
│   ├── popup/             # Interface (popup.html, popup.js, popup.css)
│   ├── background/        # Service worker
│   ├── content/           # Content scripts (autofill)
│   ├── fonts/             # Orbitron, Space Grotesk, Inter, JetBrains Mono
│   └── icons/             # arcvault-badge, arcvault-glyph, arcvault-icon16/48/128
├── database/
│   └── schema.sql         # Schema MySQL
├── add_user.py            # CLI de usuários
├── reset_password.py      # CLI de senhas
├── migrate_db.py          # Migrações do schema
└── descripto_senhas.py    # Ferramenta de descriptografia
```

---

## Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `SECRET_KEY` | Chave secreta Flask | `arcvault-dev-secret-key...` |
| `DATABASE_URL` | Conexão BD | `sqlite:///.../arcvault.db` |
| `ENCRYPTION_KEY` | Chave AES-256 | `arcvault-encryption-key-32bytes!` |
| `LEGACY_ENCRYPTION_KEY` | Chave antiga (somente leitura) | `faccpass-encryption-key-32bytes!` |
| `LDAP_SERVER` | Servidor LDAP | `ldap://localhost` |
| `JWT_EXPIRATION_HOURS` | Expiração do token | 24 |

> **Sem `.env`, a API usa SQLite** em `backend/instance/arcvault.db` e sobe na porta
> `5011`. Para MySQL, defina `DATABASE_URL` no `backend/.env`.
>
> A extensão guarda o endereço da API em `chrome.storage.local` (chave `serverUrl`) —
> fora do `.env`, porque é configuração do cliente, não do servidor.

---

## Migração do FaccPass para o ArcVault

A migração foi feita mantendo a **compatibilidade com os dados já existentes**:

### 1. Banco de dados

```sql
-- MySQL
RENAME DATABASE faccpass TO arcvault;
```

Depois, ajuste o `DATABASE_URL` no `backend/.env`:

```env
DATABASE_URL=mysql+pymysql://arcvault_user:arcvault_password@localhost/arcvault
```

Para SQLite (dev), basta renomear `backend/instance/faccpass.db` → `arcvault.db`.

### 2. Credenciais já criptografadas

O `CryptoService` tenta **a chave ativa e a chave legada** na descriptografia, então
credenciais criptografadas com a chave antiga continuam legíveis:

```env
ENCRYPTION_KEY=arcvault-encryption-key-32bytes!
LEGACY_ENCRYPTION_KEY=faccpass-encryption-key-32bytes!
```

> **Atenção:** o *salt* do PBKDF2 (`KDF_SALT` em `backend/app/services/crypto.py`)
> teve seu **valor mantido** de propósito. Alterar o salt invalida todo o conteúdo
> criptografado já gravado no banco.
>
> Depois de recriptografar tudo, remova `LEGACY_ENCRYPTION_KEY` e o bloco de
> fallback em `CryptoService.decrypt`.

### 3. Extensão

O nome do manifesto, os ícones e o `chrome.storage` mudaram para `arcvault-*`.
Reinstale a extensão ("Carregar sem compactação" → pasta `extension`) e faça login
novamente — as credenciais são do servidor, não da extensão.

---

## Segurança

- Senhas criptografadas com AES-256 (Fernet, IV único por senha)
- Derivação de chave com PBKDF2-HMAC-SHA256 e 100.000 iterações
- Autenticação via JWT com expiração
- Rate limiting contra brute force
- Auditoria de todas as operações
- CORS configurado para extensão Chrome
- Apenas `mestre` pode criar/excluir `superadmin`
- Fontes locais — nenhum recurso externo é carregado em runtime

---

## Desenvolvido por

| | |
|---|---|
| **Julia** | [@ttpmorp](https://github.com/ttpmorp) · [ttpmorp@proton.me](mailto:ttpmorp@proton.me) |

Apoio institucional: [FACC — Fundação de Apoio ao Desenvolvimento da Computação Científica](https://www.facc.org.br/)
