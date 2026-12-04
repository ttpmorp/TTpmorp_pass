"""
Routes package
"""

from app.routes.auth import auth_bp
from app.routes.passwords import passwords_bp
from app.routes.audit import audit_bp
from app.routes.sectors import sectors_bp

__all__ = ['auth_bp', 'passwords_bp', 'audit_bp', 'sectors_bp']
