from flask import Blueprint, request, jsonify
from urllib.parse import urlparse
from app import db
from app.models.password import Password
from app.models.audit import AuditLog
from app.models.sector_access import UserSectorAccess
from app.services.crypto import CryptoService
from app.utils.decorators import require_auth, require_sector_admin

passwords_bp = Blueprint('passwords', __name__)
crypto_service = CryptoService()

def _get_user_sector_ids():
    ids = [request.sector_id]
    extra = UserSectorAccess.query.filter_by(user_id=request.user_id).all()
    ids.extend(a.sector_id for a in extra if a.sector_id not in ids)
    return ids

@passwords_bp.route('/', methods=['GET'])
@require_auth
def get_passwords():
    domain = request.args.get('domain')

    sector_ids = _get_user_sector_ids()
    query = Password.query.filter(Password.sector_id.in_(sector_ids))

    if domain:
        query = query.filter(Password.site_domain.like(f'%{domain}%'))

    passwords = query.order_by(Password.site_name).all()

    return jsonify({
        'passwords': [p.to_dict() for p in passwords]
    }), 200

@passwords_bp.route('/<int:password_id>', methods=['GET'])
@require_auth
def get_password(password_id):
    sector_ids = _get_user_sector_ids()
    password = Password.query.filter(Password.id == password_id, Password.sector_id.in_(sector_ids)).first()

    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404

    try:
        decrypted_password = crypto_service.decrypt(password.encrypted_password)
    except Exception as e:
        return jsonify({'error': 'Falha ao descriptografar senha'}), 500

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
@require_sector_admin
def create_password():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Nenhum dado fornecido'}), 400

    site_name = data.get('site_name')
    plain_password = data.get('password')

    if not site_name or not plain_password:
        return jsonify({'error': 'Nome do site e senha são obrigatórios'}), 400

    site_url = data.get('site_url', '')
    site_domain = ''
    if site_url:
        try:
            parsed = urlparse(site_url)
            site_domain = parsed.netloc
        except:
            pass

    encrypted, iv = crypto_service.encrypt(plain_password)

    password = Password(
        sector_id=request.sector_id,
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
@require_sector_admin
def update_password(password_id):
    sector_ids = _get_user_sector_ids()
    password = Password.query.filter(Password.id == password_id, Password.sector_id.in_(sector_ids)).first()

    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404

    data = request.get_json()

    if not data:
        return jsonify({'error': 'Nenhum dado fornecido'}), 400

    if 'site_name' in data:
        password.site_name = data['site_name']

    if 'site_url' in data:
        password.site_url = data['site_url']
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
@require_sector_admin
def delete_password(password_id):
    sector_ids = _get_user_sector_ids()
    password = Password.query.filter(Password.id == password_id, Password.sector_id.in_(sector_ids)).first()

    if not password:
        return jsonify({'error': 'Senha não encontrada'}), 404

    site_name = password.site_name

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
    length = request.args.get('length', 16, type=int)

    if length < 8 or length > 128:
        return jsonify({'error': 'O comprimento da senha deve estar entre 8 e 128'}), 400

    generated = crypto_service.generate_secure_password(length)

    return jsonify({
        'password': generated,
        'length': length
    }), 200
