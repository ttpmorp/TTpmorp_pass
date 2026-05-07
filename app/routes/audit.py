"""
Rotas de Auditoria
"""

from flask import Blueprint, request, jsonify
from app.models.audit import AuditLog
from app.utils.decorators import require_auth, require_admin

audit_bp = Blueprint('audit', __name__)

@audit_bp.route('/logs', methods=['GET'])
@require_auth
def get_logs():
    """
    Obter logs de auditoria
    
    Parâmetros de Consulta:
        - action: Filtrar por tipo de ação (opcional)
        - limit: Número de registros para retornar (padrão: 50, máx: 100)
        - offset: Offset para paginação (padrão: 0)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - logs: Lista de entradas de log de auditoria
        - total: Número total de registros
    """
    # Usuários regulares só podem ver seus próprios logs
    # Administradores podem ver todos os logs
    user_id = request.user_id
    
    action = request.args.get('action')
    limit = min(request.args.get('limit', 50, type=int), 100)
    offset = request.args.get('offset', 0, type=int)
    
    query = AuditLog.query
    
    # Filtrar por usuário, a menos que seja admin
    if request.user_role != 'admin':
        query = query.filter_by(user_id=user_id)
    
    if action:
        query = query.filter_by(action=action)
    
    total = query.count()
    logs = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
    
    return jsonify({
        'logs': [log.to_dict() for log in logs],
        'total': total,
        'limit': limit,
        'offset': offset
    }), 200

@audit_bp.route('/my-logs', methods=['GET'])
@require_auth
def get_my_logs():
    """
    Obter logs de auditoria do usuário atual
    
    Parâmetros de Consulta:
        - limit: Número de registros para retornar (padrão: 50)
        - offset: Offset para paginação (padrão: 0)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - logs: Lista de entradas de log de auditoria
    """
    limit = min(request.args.get('limit', 50, type=int), 100)
    offset = request.args.get('offset', 0, type=int)
    
    query = AuditLog.query.filter_by(user_id=request.user_id)
    total = query.count()
    logs = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
    
    return jsonify({
        'logs': [log.to_dict() for log in logs],
        'total': total,
        'limit': limit,
        'offset': offset
    }), 200

@audit_bp.route('/stats', methods=['GET'])
@require_admin
def get_stats():
    """
    Obter estatísticas de auditoria (somente admin)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - stats: Estatísticas sobre o uso do sistema
    """
    from app.models.user import User
    from app.models.password import Password
    from sqlalchemy import func
    
    # Contar várias métricas
    total_users = User.query.count()
    total_passwords = Password.query.count()
    total_logins = AuditLog.query.filter_by(action='LOGIN').count()
    total_password_views = AuditLog.query.filter_by(action='VIEW_PASSWORD').count()
    
    # Atividade recente (últimas 24 horas)
    from datetime import datetime, timedelta
    recent_time = datetime.utcnow() - timedelta(hours=24)
    recent_logins = AuditLog.query.filter(
        AuditLog.action == 'LOGIN',
        AuditLog.timestamp >= recent_time
    ).count()
    
    return jsonify({
        'stats': {
            'total_users': total_users,
            'total_passwords': total_passwords,
            'total_logins': total_logins,
            'total_password_views': total_password_views,
            'recent_logins_24h': recent_logins
        }
    }), 200
