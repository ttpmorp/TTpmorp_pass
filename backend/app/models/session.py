"""
Modelo de Sessão
"""

from app import db
from datetime import datetime

class Session(db.Model):
    """Modelo de sessão para gerenciar sessões de usuários"""
    __tablename__ = 'sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    token_hash = db.Column(db.String(255), unique=True, nullable=False, index=True)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True)
    
    def __init__(self, user_id, token_hash, ip_address=None, user_agent=None, expires_at=None):
        self.user_id = user_id
        self.token_hash = token_hash
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.expires_at = expires_at
    
    def to_dict(self):
        """Converter sessão para dicionário"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_active': self.is_active
        }
    
    def deactivate(self):
        """Desativar sessão"""
        self.is_active = False
        db.session.commit()
    
    def is_expired(self):
        """Verificar se a sessão expirou"""
        return datetime.utcnow() > self.expires_at
    
    def __repr__(self):
        return f'<Session {self.id} for user {self.user_id}>'
