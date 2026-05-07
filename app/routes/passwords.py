"""
Rotas de Senhas
"""

from flask import Blueprint, request, jsonify
from urllib.parse import urlparse
from app import db
from app.models.password import Password
from app.models.audit import AuditLog
from app.services.crypto import CryptoService
from app.utils.decorators import require_auth

passwords_bp = Blueprint('passwords', __name__)
crypto_service = CryptoService()

@passwords_bp.route('/', methods=['GET'])
@require_auth
def get_passwords():
    """
    Obter todas as senhas do usuário atual
    
    Parâmetros de Consulta:
        - domain: Filtrar por domínio do site (opcional)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - passwords: Lista de entradas de senha (sem dados criptografados)
    """
    domain = request.args.get('domain')
    
    query = Password.query.filter_by(user_id=request.user_id)
    
    if domain:
        query = query.filter(Password.site_domain.like(f'%{domain}%'))
    
    passwords = query.order_by(Password.site_name).all()
    
    return jsonify({
        'passwords': [p.to_dict() for p in passwords]
    }), 200

@passwords_bp.route('/<int:password_id>', methods=['GET'])
@require_auth
def get_password(password_id):
    """
    Obter uma senha específica com valor descriptografado
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - password: Entrada de senha com senha descriptografada
    """
    password = Password.query.filter_by(id=password_id, user_id=request.user_id).first()
    
    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404
    
    # Descriptografar senha
    try:
        decrypted_password = crypto_service.decrypt(password.encrypted_password)
    except Exception as e:
        return jsonify({'error': 'Falha ao descriptografar senha'}), 500
    
    # Registrar acesso
    AuditLog.log_action(
        user_id=request.user_id,
        action='VIEW_PASSWORD',
        password_id=password_id,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent')
    )
    
    result = password.to_dict()
    result['password'] = decrypted_password
    
    return jsonify({'password': result}), 200

@passwords_bp.route('/', methods=['POST'])
@require_auth
def create_password():
    """
    Criar uma nova entrada de senha
    
    Corpo da Requisição:
        - site_name: Nome do site/serviço
        - site_url: URL do site (opcional)
        - username_credential: Nome de usuário para o site (opcional)
        - password: Senha para armazenar
        - notes: Notas adicionais (opcional)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - password: Entrada de senha criada
    """
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Nenhum dado fornecido'}), 400
    
    site_name = data.get('site_name')
    plain_password = data.get('password')
    
    if not site_name or not plain_password:
        return jsonify({'error': 'Nome do site e senha são obrigatórios'}), 400
    
    # Extrair domínio da URL
    site_url = data.get('site_url', '')
    site_domain = ''
    if site_url:
        try:
            parsed = urlparse(site_url)
            site_domain = parsed.netloc
        except:
            pass
    
    # Criptografar senha
    encrypted, iv = crypto_service.encrypt(plain_password)
    
    # Criar entrada de senha
    password = Password(
        user_id=request.user_id,
        site_name=site_name,
        site_url=site_url,
        site_domain=site_domain,
        username_credential=data.get('username_credential'),
        encrypted_password=encrypted,
        iv=iv or '',
        notes=data.get('notes')
    )
    
    db.session.add(password)
    db.session.commit()
    
    # Registrar criação
    AuditLog.log_action(
        user_id=request.user_id,
        action='CREATE_PASSWORD',
        password_id=password.id,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent'),
        details=f'Senha criada para {site_name}'
    )
    
    return jsonify({
        'success': True,
        'password': password.to_dict()
    }), 201

@passwords_bp.route('/<int:password_id>', methods=['PUT'])
@require_auth
def update_password(password_id):
    """
    Atualizar uma entrada de senha existente
    
    Corpo da Requisição:
        - site_name: Nome do site/serviço (opcional)
        - site_url: URL do site (opcional)
        - username_credential: Nome de usuário para o site (opcional)
        - password: Nova senha (opcional)
        - notes: Notas adicionais (opcional)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - password: Entrada de senha atualizada
    """
    password = Password.query.filter_by(id=password_id, user_id=request.user_id).first()
    
    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Nenhum dado fornecido'}), 400
    
    # Atualizar campos
    if 'site_name' in data:
        password.site_name = data['site_name']
    
    if 'site_url' in data:
        password.site_url = data['site_url']
        # Atualizar domínio
        try:
            parsed = urlparse(data['site_url'])
            password.site_domain = parsed.netloc
        except:
            pass
    
    if 'username_credential' in data:
        password.username_credential = data['username_credential']
    
    if 'password' in data:
        encrypted, iv = crypto_service.encrypt(data['password'])
        password.encrypted_password = encrypted
        password.iv = iv or ''
    
    if 'notes' in data:
        password.notes = data['notes']
    
    db.session.commit()
    
    # Registrar atualização
    AuditLog.log_action(
        user_id=request.user_id,
        action='UPDATE_PASSWORD',
        password_id=password_id,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent'),
        details=f'Senha atualizada para {password.site_name}'
    )
    
    return jsonify({
        'success': True,
        'password': password.to_dict()
    }), 200

@passwords_bp.route('/<int:password_id>', methods=['DELETE'])
@require_auth
def delete_password(password_id):
    """
    Excluir uma entrada de senha
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - success: True se excluído
    """
    password = Password.query.filter_by(id=password_id, user_id=request.user_id).first()
    
    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404
    
    site_name = password.site_name
    
    # Registrar exclusão antes de remover
    AuditLog.log_action(
        user_id=request.user_id,
        action='DELETE_PASSWORD',
        password_id=password_id,
        ip_address=request.remote_addr,
        user_agent=request.headers.get('User-Agent'),
        details=f'Senha excluída para {site_name}'
    )
    
    db.session.delete(password)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Senha excluída com sucesso'
    }), 200

@passwords_bp.route('/generate', methods=['GET'])
@require_auth
def generate_password():
    """
    Gerar uma senha segura aleatória
    
    Parâmetros de Consulta:
        - length: Comprimento da senha (padrão: 16)
    
    Cabeçalhos:
        - Authorization: Bearer <token>
    
    Retorna:
        - password: Senha gerada
    """
    length = request.args.get('length', 16, type=int)
    
    if length < 8 or length > 128:
        return jsonify({'error': 'O comprimento da senha deve estar entre 8 e 128'}), 400
    
    generated = crypto_service.generate_secure_password(length)
    
    return jsonify({
        'password': generated,
        'length': length
    }), 200
