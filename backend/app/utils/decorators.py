from functools import wraps
from flask import request, jsonify
from app.services.auth_service import AuthService

auth_service = AuthService()

def _extract_and_verify():
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None, 'Cabeçalho de autorização ausente', 401
    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None, 'Formato do cabeçalho de autorização inválido', 401
    token = parts[1]
    payload = auth_service.verify_token(token)
    if not payload:
        return None, 'Token inválido ou expirado', 401
    return payload, None, None

def _set_request_context(payload, token):
    request.user_id = payload['user_id']
    request.user_role = payload['role']
    request.sector_id = payload.get('sector_id')
    request.token = token

def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        payload, error, status = _extract_and_verify()
        if error:
            return jsonify({'error': error}), status
        token = request.headers.get('Authorization').split()[1]
        _set_request_context(payload, token)
        return f(*args, **kwargs)
    return decorated_function

def require_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        payload, error, status = _extract_and_verify()
        if error:
            return jsonify({'error': error}), status
        if payload['role'] not in ('superadmin', 'mestre'):
            return jsonify({'error': 'Acesso de administrador necessário'}), 403
        token = request.headers.get('Authorization').split()[1]
        _set_request_context(payload, token)
        return f(*args, **kwargs)
    return decorated_function

def require_mestre(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        payload, error, status = _extract_and_verify()
        if error:
            return jsonify({'error': error}), status
        if payload['role'] != 'mestre':
            return jsonify({'error': 'Acesso de mestre necessário'}), 403
        token = request.headers.get('Authorization').split()[1]
        _set_request_context(payload, token)
        return f(*args, **kwargs)
    return decorated_function

def require_sector_admin(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        payload, error, status = _extract_and_verify()
        if error:
            return jsonify({'error': error}), status
        if payload['role'] not in ('admin', 'superadmin', 'mestre'):
            return jsonify({'error': 'Acesso de administrador do setor necessário'}), 403
        token = request.headers.get('Authorization').split()[1]
        _set_request_context(payload, token)
        return f(*args, **kwargs)
    return decorated_function
