"""
Cliente LDAP para Integração com Active Directory
"""

from flask import current_app

# Tentar importar ldap, mas não falhar se não estiver disponível
try:
    import ldap
    LDAP_AVAILABLE = True
except ImportError:
    LDAP_AVAILABLE = False
    print("AVISO: python-ldap não instalado. Autenticação LDAP desativada.")

class LDAPClient:
    """Cliente para autenticação LDAP/Active Directory"""
    
    def __init__(self):
        self.server = None
        self.port = None
        self.base_dn = None
        self.use_ssl = False
        self._load_config()
    
    def _load_config(self):
        """Carregar configuração da configuração do Flask app"""
        try:
            self.server = current_app.config.get('LDAP_SERVER', 'ldap://localhost')
            self.port = current_app.config.get('LDAP_PORT', 389)
            self.base_dn = current_app.config.get('LDAP_BASE_DN', 'DC=company,DC=com')
            self.use_ssl = current_app.config.get('LDAP_USE_SSL', False)
        except RuntimeError:
            # Fora do contexto do app, usar padrões
            pass
    
    def authenticate(self, username, password):
        """
        Autenticar usuário contra LDAP/AD
        
        Args:
            username: Nome de usuário (sAMAccountName ou userPrincipalName)
            password: Senha do usuário
            
        Retorna:
            dict: Informações do usuário se autenticado, None caso contrário
        """
        if not LDAP_AVAILABLE:
            return None
            
        try:
            # Inicializar conexão LDAP
            ldap_uri = f"{'ldaps' if self.use_ssl else 'ldap'}://{self.server}:{self.port}"
            conn = ldap.initialize(ldap_uri)
            conn.set_option(ldap.OPT_REFERRALS, 0)
            conn.set_option(ldap.OPT_PROTOCOL_VERSION, 3)
            
            # Construir DN do usuário
            # Tentar diferentes formatos para AD
            user_dn = f"{username}@{self.base_dn.replace('DC=', '').replace(',', '.')}"
            
            # Tentar bind (autenticação)
            conn.simple_bind_s(user_dn, password)
            
            # Buscar detalhes do usuário
            search_filter = f"(sAMAccountName={username})"
            attrs = ['displayName', 'mail', 'department', 'employeeID', 'memberOf']
            
            result = conn.search_s(self.base_dn, ldap.SCOPE_SUBTREE, search_filter, attrs)
            
            if result:
                dn, entry = result[0]
                user_info = {
                    'username': username,
                    'display_name': entry.get('displayName', [b''])[0].decode('utf-8'),
                    'email': entry.get('mail', [b''])[0].decode('utf-8'),
                    'department': entry.get('department', [b''])[0].decode('utf-8') if entry.get('department') else None,
                    'employee_id': entry.get('employeeID', [b''])[0].decode('utf-8') if entry.get('employeeID') else None,
                    'groups': [g.decode('utf-8') for g in entry.get('memberOf', [])]
                }
                conn.unbind_s()
                return user_info
            
            conn.unbind_s()
            return None
            
        except ldap.INVALID_CREDENTIALS:
            return None
        except ldap.LDAPError as e:
            print(f"Erro LDAP: {e}")
            return None
        except Exception as e:
            print(f"Erro de autenticação: {e}")
            return None
    
    def test_connection(self):
        """
        Testar conexão LDAP
        
        Retorna:
            bool: True se conexão bem-sucedida
        """
        if not LDAP_AVAILABLE:
            return False
            
        try:
            ldap_uri = f"{'ldaps' if self.use_ssl else 'ldap'}://{self.server}:{self.port}"
            conn = ldap.initialize(ldap_uri)
            conn.set_option(ldap.OPT_PROTOCOL_VERSION, 3)
            conn.unbind_s()
            return True
        except Exception as e:
            print(f"Teste de conexão LDAP falhou: {e}")
            return False
