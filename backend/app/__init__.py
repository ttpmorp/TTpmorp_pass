"""
Fábrica da Aplicação ArcVault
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
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'arcvault-dev-secret-key-change-in-production')
    database_url = os.environ.get('DATABASE_URL', f'sqlite:///{instance_path}/arcvault.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_EXPIRATION_HOURS'] = int(os.environ.get('JWT_EXPIRATION_HOURS', 24))
    app.config['ENCRYPTION_KEY'] = os.environ.get('ENCRYPTION_KEY', 'arcvault-encryption-key-32bytes!')
    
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
    
    from app.routes.auth import auth_bp
    from app.routes.passwords import passwords_bp
    from app.routes.audit import audit_bp
    from app.routes.sectors import sectors_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(passwords_bp, url_prefix='/api/passwords')
    app.register_blueprint(audit_bp, url_prefix='/api/audit')
    app.register_blueprint(sectors_bp, url_prefix='/api/sectors')
    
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
        return {'status': 'healthy', 'service': 'ArcVault API', 'version': '1.0.0'}, 200

    # Criar tabelas do banco de dados e usuário admin padrão
    with app.app_context():
        db.create_all()
        
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)

        # Migração: colunas users
        user_columns = [col['name'] for col in inspector.get_columns('users')]
        if 'password_hash' not in user_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255)"))
                    conn.commit()
                print("Coluna password_hash adicionada")
            except Exception as e:
                print(f"Aviso: {str(e)}")

        if 'must_change_password' not in user_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN must_change_password BOOLEAN DEFAULT 1"))
                    conn.commit()
                print("Coluna must_change_password adicionada")
            except Exception as e:
                print(f"Aviso: {str(e)}")

        if 'sector_id' not in user_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN sector_id INTEGER REFERENCES sectors(id)"))
                    conn.commit()
                print("Coluna sector_id adicionada em users")
            except Exception as e:
                print(f"Aviso: {str(e)}")

        # Migração: colunas passwords
        pw_columns = [col['name'] for col in inspector.get_columns('passwords')]
        if 'user_id' in pw_columns and 'sector_id' not in pw_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE passwords ADD COLUMN sector_id INTEGER REFERENCES sectors(id)"))
                    conn.commit()
                print("Coluna sector_id adicionada em passwords")
            except Exception as e:
                print(f"Aviso: {str(e)}")

        # Migração: criar tabela user_sector_access se não existir
        try:
            with db.engine.connect() as conn:
                conn.execute(text("""
                    CREATE TABLE IF NOT EXISTS user_sector_access (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL REFERENCES users(id),
                        sector_id INTEGER NOT NULL REFERENCES sectors(id),
                        granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """))
                conn.commit()
            print("Tabela user_sector_access criada")
        except Exception as e:
            print(f"Aviso user_sector_access: {str(e)}")

        # Migração: remover department/employee_id se existirem
        if 'department' in user_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users DROP COLUMN department"))
                    conn.commit()
                print("Coluna department removida de users")
            except Exception as e:
                print(f"Aviso ao remover department: {str(e)}")
        if 'employee_id' in user_columns:
            try:
                with db.engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users DROP COLUMN employee_id"))
                    conn.commit()
                print("Coluna employee_id removida de users")
            except Exception as e:
                print(f"Aviso ao remover employee_id: {str(e)}")

        # Criar setor padrão "TI" se não existir
        from app.models.sector import Sector
        from app.models.user import User
        ti_sector = Sector.query.filter_by(name='TI').first()
        if not ti_sector:
            ti_sector = Sector(name='TI', description='Setor de Tecnologia da Informação')
            db.session.add(ti_sector)
            db.session.commit()
            print("Setor TI criado")

        # Criar usuário superadmin padrão se não existir
        '''try:
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                admin = User(
                    username='admin',
                    email='admin@empresa.com',
                    role='superadmin',
                    sector_id=ti_sector.id if ti_sector else None
                )
                db.session.add(admin)
                db.session.commit()
                print("Usuário superadmin criado! Credenciais: suporte / suporte")
            else:
                if admin.role != 'superadmin':
                    admin.role = 'superadmin'
                    if not admin.sector_id and ti_sector:
                        admin.sector_id = ti_sector.id
                    db.session.commit()
                    print("Usuário admin atualizado para superadmin")
        except Exception as e:
            db.session.rollback()
            print(f"Aviso: {str(e)}")'''

        # Migração: tornar suporte o mestre
        try:
            suporte = User.query.filter_by(username='suporte').first()
            if suporte and suporte.role != 'mestre':
                suporte.role = 'mestre'
                db.session.commit()
                print("Usuário suporte promovido a mestre")
        except Exception as e:
            db.session.rollback()
            print(f"Aviso migração mestre: {str(e)}")

    return app
