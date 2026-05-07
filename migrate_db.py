#!/usr/bin/env python3
"""
Script para migrar o banco de dados e adicionar colunas de senha
"""

import os
import sys

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app import create_app, db
from app.models.user import User

def migrate_database():
    """Adicionar novas colunas ao banco de dados"""
    app = create_app()
    
    with app.app_context():
        # Criar um inspector para verificar colunas existentes
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        columns = [col['name'] for col in inspector.get_columns('users')]
        
        print("Colunas atuais na tabela users:")
        for col in columns:
            print(f"  - {col}")
        
        # Adicionar password_hash se não existir
        if 'password_hash' not in columns:
            print("\nAdicionando coluna password_hash...")
            with db.engine.connect() as conn:
                from sqlalchemy import text
                conn.execute(text("ALTER TABLE users ADD COLUMN password_hash VARCHAR(255)"))
                conn.commit()
            print("✅ Coluna password_hash adicionada")
        else:
            print("\n✓ Coluna password_hash já existe")
        
        # Adicionar must_change_password se não existir
        if 'must_change_password' not in columns:
            print("Adicionando coluna must_change_password...")
            with db.engine.connect() as conn:
                from sqlalchemy import text
                conn.execute(text("ALTER TABLE users ADD COLUMN must_change_password BOOLEAN DEFAULT 1"))
                conn.commit()
            print("✅ Coluna must_change_password adicionada")
        else:
            print("✓ Coluna must_change_password já existe")
        
        # Mostrar usuários
        print("\n📋 Usuários no sistema:")
        users = User.query.all()
        for user in users:
            has_password = "✅ Sim" if user.password_hash else "❌ Não"
            print(f"  - {user.username}: senha hash = {has_password}")

if __name__ == '__main__':
    print("=" * 80)
    print("ttpmorp_pass - Migração do Banco de Dados")
    print("=" * 80)
    print()
    
    migrate_database()
    
    print("\n" + "=" * 80)
    print("Migração concluída com sucesso!")
    print("=" * 80)
