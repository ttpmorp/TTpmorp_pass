"""
Decoradores para autenticação e autorização
"""

from functools import wraps
from flask import request, jsonify
from app.services.auth_service import AuthService

auth_service = AuthService()

def require_auth(f):
    """Decorador para exigir autenticação"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'error': 'Cabeçalho de autorização ausente'}), 401
        
        # Extrair token de "Bearer <token>"
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Formato do cabeçalho de autorização inválido'}), 401
        
        token = parts[1]
        payload = auth_service.verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Token inválido ou expirado'}), 401
        
        # Adicionar informações do usuário ao contexto da requisição
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        request.token = token
        
        return f(*args, **kwargs)
    
    return decorated_function

def require_admin(f):
    """Decorador para exigir papel de administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'error': 'Cabeçalho de autorização ausente'}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return jsonify({'error': 'Formato do cabeçalho de autorização inválido'}), 401
        
        token = parts[1]
        payload = auth_service.verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Token inválido ou expirado'}), 401
        
        if payload['role'] != 'admin':
            return jsonify({'error': 'Acesso de administrador necessário'}), 403
        
        request.user_id = payload['user_id']
        request.user_role = payload['role']
        request.token = token
        
        return f(*args, **kwargs)
    
    return decorated_function
