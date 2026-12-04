from app import db
from datetime import datetime

class UserSectorAccess(db.Model):
    __tablename__ = 'user_sector_access'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    sector_id = db.Column(db.Integer, db.ForeignKey('sectors.id'), nullable=False, index=True)
    granted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'sector_id': self.sector_id,
            'granted_at': self.granted_at.isoformat() if self.granted_at else None
        }

    def __repr__(self):
        return f'<UserSectorAccess user={self.user_id} sector={self.sector_id}>'
