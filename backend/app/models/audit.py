"""
Modelo de Log de Auditoria
"""

from app import db
from datetime import datetime

class AuditLog(db.Model):
    """Modelo de log de auditoria para rastrear todas as ações"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    password_id = db.Column(db.Integer, db.ForeignKey('passwords.id'), index=True)
    action = db.Column(db.String(50), nullable=False, index=True)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    details = db.Column(db.Text)
    
    def __init__(self, user_id, action, password_id=None, ip_address=None, user_agent=None, details=None):
        self.user_id = user_id
        self.action = action
        self.password_id = password_id
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.details = details
    
    def to_dict(self):
        """Converter log de auditoria para dicionário"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'password_id': self.password_id,
            'action': self.action,
            'ip_address': self.ip_address,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'details': self.details
        }
    
    @staticmethod
    def log_action(user_id, action, password_id=None, ip_address=None, user_agent=None, details=None):
        """Método estático para criar entrada de log de auditoria"""
        log = AuditLog(
            user_id=user_id,
            action=action,
            password_id=password_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details
        )
        db.session.add(log)
        db.session.commit()
        return log
    
    def __repr__(self):
        return f'<AuditLog {self.action} por usuário {self.user_id}>'
