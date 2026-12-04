from app import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    sector_id = db.Column(db.Integer, db.ForeignKey('sectors.id'), nullable=True, index=True)
    role = db.Column(db.String(50), default='viewer')
    password_hash = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    must_change_password = db.Column(db.Boolean, default=True)

    sessions = db.relationship('Session', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        import bcrypt
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        self.password_hash = hashed.decode('utf-8')
        self.must_change_password = False

    def check_password(self, password):
        import bcrypt
        if not self.password_hash:
            return False
        password_bytes = password.encode('utf-8')
        hash_bytes = self.password_hash.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hash_bytes)

    def to_dict(self):
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'must_change_password': self.must_change_password,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        if self.sector:
            data['sector_id'] = self.sector_id
            data['sector_name'] = self.sector.name
        else:
            data['sector_id'] = None
            data['sector_name'] = None

        from app.models.sector_access import UserSectorAccess
        extras = UserSectorAccess.query.filter_by(user_id=self.id).all()
        from app.models.sector import Sector
        data['extra_sectors'] = []
        for a in extras:
            s = db.session.get(Sector, a.sector_id)
            if s:
                data['extra_sectors'].append({'id': s.id, 'name': s.name})
        return data

    def update_last_login(self):
        self.last_login = datetime.utcnow()
        db.session.commit()

    def __repr__(self):
        return f'<User {self.username}>'
