"""
Modelo de Senha
"""

from app import db
from datetime import datetime

class Password(db.Model):
    """Modelo de senha para armazenar credenciais criptografadas"""
    __tablename__ = 'passwords'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    site_name = db.Column(db.String(255), nullable=False)
    site_url = db.Column(db.String(500))
    site_domain = db.Column(db.String(255), index=True)
    username_credential = db.Column(db.String(255))
    encrypted_password = db.Column(db.Text, nullable=False)
    iv = db.Column(db.String(255), nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    audit_logs = db.relationship('AuditLog', backref='password', lazy='dynamic')
    
    def __init__(self, user_id, site_name, site_url=None, site_domain=None, 
                 username_credential=None, encrypted_password=None, iv=None, notes=None):
        self.user_id = user_id
        self.site_name = site_name
        self.site_url = site_url
        self.site_domain = site_domain
        self.username_credential = username_credential
        self.encrypted_password = encrypted_password
        self.iv = iv
        self.notes = notes
    
    def to_dict(self, include_encrypted=False):
        """Converter senha para dicionário"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'site_name': self.site_name,
            'site_url': self.site_url,
            'site_domain': self.site_domain,
            'username_credential': self.username_credential,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_encrypted:
            data['encrypted_password'] = self.encrypted_password
            data['iv'] = self.iv
        
        return data
    
    def __repr__(self):
        return f'<Password {self.site_name} for user {self.user_id}>'
