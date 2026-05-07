"""
ttpmorp_pass Application Factory
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os

# Inicializar extensões
db = SQLAlchemy()
limiter = Limiter(key_func=get_remote_address)

def create_app(config_name=None):
    """Padrão factory da aplicação"""
    app = Flask(__name__)
    
    # Garantir que o diretório instance existe para SQLite
    instance_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
    os.makedirs(instance_path, exist_ok=True)
    
    # Carregar configuração - usar SQLite por padrão para desenvolvimento
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'ttpmorp_pass-dev-secret-key-change-in-production')
    database_url = os.environ.get('DATABASE_URL', f'sqlite:///{instance_path}/ttpmorp_pass.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_EXPIRATION_HOURS'] = int(os.environ.get('JWT_EXPIRATION_HOURS', 24))
    app.config['ENCRYPTION_KEY'] = os.environ.get('ENCRYPTION_KEY', 'ttpmorp_pass-encryption-key-32bytes!')
    
    # Configuração LDAP (para integração AD)
    app.config['LDAP_SERVER'] = os.environ.get('LDAP_SERVER', 'ldap://localhost')
    app.config['LDAP_PORT'] = int(os.environ.get('LDAP_PORT', 389))
    app.config['LDAP_BASE_DN'] = os.environ.get('LDAP_BASE_DN', 'DC=company,DC=com')
    app.config['LDAP_USE_SSL'] = os.environ.get('LDAP_USE_SSL', 'False').lower() == 'true'
    
    # Inicializar extensões
    db.init_app(app)
    
    # Configuração CORS melhorada para suportar extensões Chrome e file://
    CORS(app, resources={
        r"/api/*": {
            "origins": ["*", "chrome-extension://*", "file://*", "null"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "Accept"],
            "expose_headers": ["Content-Type", "Authorization"],
            "supports_credentials": True,
            "max_age": 3600
        }
    })
    limiter.init_app(app)
    
    # Registrar blueprints
    from app.routes.auth import auth_bp
    from app.routes.passwords import passwords_bp
    from app.routes.audit import audit_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(passwords_bp, url_prefix='/api/passwords')
    app.register_blueprint(audit_bp, url_prefix='/api/audit')
    
    # Handlers de erro
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Não encontrado'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Erro interno do servidor'}, 500
    
    # Handler para preflight requests (OPTIONS)
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Accept')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        response.headers.add('Access-Control-Expose-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Max-Age', '3600')
        return response

    # Endpoint de health check
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'service': 'ttpmorp_pass API'}, 200

    # Criar tabelas do banco de dados e usuário admin padrão
    with app.app_context():
        db.create_all()
        
        # Adicionar novas colunas se não existirem (migração)
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('users')]
        
        if 'password_hash' not in columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255)"))
                    conn.commit()
                print("Coluna password_hash adicionada ao banco de dados")
            except Exception as e:
                print(f"Aviso ao adicionar password_hash: {str(e)}")
        
        if 'must_change_password' not in columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN must_change_password BOOLEAN DEFAULT 1"))
                    conn.commit()
                print("Coluna must_change_password adicionada ao banco de dados")
            except Exception as e:
                print(f"Aviso ao adicionar must_change_password: {str(e)}")
        
        # Criar usuário admin padrão se não existir
        from app.models.user import User
        try:
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    email='admin@empresa.com',
                    employee_id='ADMIN001',
                    department='TI',
                    role='admin'
                )
                db.session.add(admin)
                db.session.commit()
                print("Usuário admin criado com sucesso! Credenciais: admin / admin123")
        except Exception as e:
            db.session.rollback()
            print(f"Aviso: Usuário admin pode já existir: {str(e)}")
    
    return app
