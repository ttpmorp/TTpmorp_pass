"""
Serviço de Autenticação
"""

import jwt
import hashlib
import uuid
from datetime import datetime, timedelta
from flask import current_app, request
from app import db
from app.models.user import User
from app.models.session import Session
from app.models.audit import AuditLog
from app.services.ldap_client import LDAPClient
from app.services.crypto import CryptoService

class AuthService:
    """Serviço para lidar com autenticação"""
    
    def __init__(self):
        self.ldap_client = LDAPClient()
        self.crypto = CryptoService()
    
    def authenticate_user(self, username, password):
        """
        Autenticar usuário e criar sessão
        
        Args:
            username: Nome de usuário
            password: Senha
            
        Retorna:
            dict: Token e informações do usuário se bem-sucedido, None caso contrário
        """
        # Tentar autenticação LDAP primeiro
        ldap_user = self.ldap_client.authenticate(username, password)
        
        if ldap_user:
            # Obter ou criar usuário local
            user = User.query.filter_by(username=username).first()
            
            if not user:
                from app.models.sector import Sector
                dept = ldap_user.get('department')
                sector = None
                if dept:
                    sector = Sector.query.filter_by(name=dept).first()
                    if not sector:
                        sector = Sector(name=dept, description=f'Setor importado do AD')
                        db.session.add(sector)
                        db.session.commit()

                user = User(
                    username=username,
                    email=ldap_user.get('email', f'{username}@company.com'),
                    sector_id=sector.id if sector else None,
                    role='admin' if 'Domain Admins' in ldap_user.get('groups', []) else 'viewer'
                )
                db.session.add(user)
                db.session.commit()
            
            if not user.is_active:
                return None
            
            # Atualizar último login
            user.update_last_login()
            
            # Criar token JWT
            token = self._generate_token(user)
            
            # Criar sessão
            session = Session(
                user_id=user.id,
                token_hash=self.crypto.hash_token(token),
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent'),
                expires_at=datetime.utcnow() + timedelta(hours=current_app.config['JWT_EXPIRATION_HOURS'])
            )
            db.session.add(session)
            db.session.commit()
            
            # Registrar autenticação
            AuditLog.log_action(
                user_id=user.id,
                action='LOGIN',
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent'),
                details='Autenticação LDAP bem-sucedida'
            )
            
            return {
                'token': token,
                'user': user.to_dict(),
                'expires_in': current_app.config['JWT_EXPIRATION_HOURS'] * 3600
            }
        
        # Fallback: Verificar usuários locais
        user = User.query.filter_by(username=username).first()
        
        if user and user.is_active:
            # Verificar senha
            password_valid = False
            
            # Se usuário tem hash de senha, usar bcrypt
            if user.password_hash:
                if user.check_password(password):
                    password_valid = True
            else:
                # Fallback para usuários antigos sem hash:
                # 1. Admin pode usar 'admin123'
                # 2. Ou a senha pode ser igual ao username (para primeiro acesso)
                if username == 'admin' and password == 'admin123':
                    password_valid = True
                elif password == user.username:
                    password_valid = True
            
            if password_valid:
                user.update_last_login()
                token = self._generate_token(user)
                
                session = Session(
                    user_id=user.id,
                    token_hash=self.crypto.hash_token(token),
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent'),
                    expires_at=datetime.utcnow() + timedelta(hours=current_app.config['JWT_EXPIRATION_HOURS'])
                )
                db.session.add(session)
                db.session.commit()
                
                AuditLog.log_action(
                    user_id=user.id,
                    action='LOGIN',
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent'),
                    details='Autenticação local bem-sucedida'
                )
                
                return {
                    'token': token,
                    'user': user.to_dict(),
                    'expires_in': current_app.config['JWT_EXPIRATION_HOURS'] * 3600
                }
        
        return None
    
    def _generate_token(self, user):
        """Gerar token JWT"""
        payload = {
            'user_id': user.id,
            'username': user.username,
            'role': user.role,
            'sector_id': user.sector_id,
            'jti': str(uuid.uuid4()),
            'exp': datetime.utcnow() + timedelta(hours=current_app.config['JWT_EXPIRATION_HOURS']),
            'iat': datetime.utcnow()
        }
        return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    
    def verify_token(self, token):
        """
        Verificar token JWT
        
        Args:
            token: Token JWT
            
        Retorna:
            dict: Payload do token se válido, None caso contrário
        """
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            
            # Verificar se a sessão ainda está ativa
            token_hash = self.crypto.hash_token(token)
            session = Session.query.filter_by(token_hash=token_hash, is_active=True).first()
            
            if not session or session.is_expired():
                return None
            
            return payload
            
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def logout(self, token):
        """
        Deslogar usuário desativando a sessão
        
        Args:
            token: Token JWT
            
        Retorna:
            bool: True se bem-sucedido
        """
        try:
            token_hash = self.crypto.hash_token(token)
            session = Session.query.filter_by(token_hash=token_hash).first()
            
            if session:
                session.deactivate()
                AuditLog.log_action(
                    user_id=session.user_id,
                    action='LOGOUT',
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent')
                )
                return True
            return False
        except Exception:
            return False
    
    def get_current_user(self, token):
        """
        Obter usuário atual a partir do token
        
        Args:
            token: Token JWT
            
        Retorna:
            User: Objeto do usuário se válido, None caso contrário
        """
        payload = self.verify_token(token)
        if payload:
            return User.query.get(payload['user_id'])
        return None
