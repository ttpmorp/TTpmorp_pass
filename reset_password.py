#!/usr/bin/env python3
"""
Script para resetar senha de usuários
"""

import os
import sys
import argparse

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app import create_app, db
from app.models.user import User

def reset_password(username):
    """
    Resetar senha de um usuário para o username
    """
    app = create_app()
    
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        
        if not user:
            print(f"Erro: Usuário '{username}' não encontrado!")
            return False
        
        # Resetar senha
        user.password_hash = None
        user.must_change_password = True
        db.session.commit()
        
        print(f"Senha do usuário '{username}' foi resetada!")
        print(f"\n Credenciais temporárias:")
        print(f"   Usuário: {user.username}")
        print(f"   Senha: {user.username}")
        print(f"\n IMPORTANTE: O usuário deverá trocar a senha no próximo login!")
        
        return True

def set_temporary_password(username, new_password):
    """
    Definir uma senha temporária específica
    """
    app = create_app()
    
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        
        if not user:
            print(f"Erro: Usuário '{username}' não encontrado!")
            return False
        
        if len(new_password) < 6:
            print(f"Erro: A senha deve ter pelo menos 6 caracteres!")
            return False
        
        # Definir nova senha
        user.set_password(new_password)
        user.must_change_password = True
        db.session.commit()
        
        print(f"Senha temporária definida para '{username}'!")
        print(f"\n Credenciais temporárias:")
        print(f"   Usuário: {user.username}")
        print(f"   Senha: {new_password}")
        print(f"\n IMPORTANTE: O usuário deverá trocar a senha no próximo login!")
        
        return True

def list_users_without_password():
    """Listar usuários que ainda não definiram senha com hash"""
    app = create_app()
    
    with app.app_context():
        users = User.query.filter(
            (User.password_hash == None) | (User.must_change_password == True)
        ).all()
        
        if not users:
            print("\n Todos os usuários já definiram suas senhas.")
            return
        
        print(f"\n Usuários que precisam definir/trocar senha: {len(users)}\n")
        print("=" * 80)
        
        for user in users:
            sector_name = user.sector.name if user.sector else 'N/A'
            print(f"\n ID: {user.id}")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Setor: {sector_name}")
            print(f"   Must Change Password: {'Sim' if user.must_change_password else 'Não'}")
            print("-" * 80)

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(
        description='ArcVault - Gerenciamento de Senhas de Usuários',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Resetar senha para o username (senha = username)
  python reset_password.py reset --username joao.silva

  # Definir senha temporária específica
  python reset_password.py set-temp --username joao.silva --password Temp123!

  # Listar usuários que precisam trocar senha
  python reset_password.py list
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comando a executar')
    
    # Comando: reset
    reset_parser = subparsers.add_parser('reset', help='Resetar senha para username')
    reset_parser.add_argument('--username', required=True, help='Nome de usuário')
    
    # Comando: set-temp
    set_temp_parser = subparsers.add_parser('set-temp', help='Definir senha temporária')
    set_temp_parser.add_argument('--username', required=True, help='Nome de usuário')
    set_temp_parser.add_argument('--password', required=True, help='Senha temporária')
    
    # Comando: list
    subparsers.add_parser('list', help='Listar usuários que precisam trocar senha')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    print("=" * 80)
    print("ArcVault - Gerenciamento de Senhas")
    print("=" * 80)
    print()
    
    if args.command == 'reset':
        reset_password(args.username)
    
    elif args.command == 'set-temp':
        set_temporary_password(args.username, args.password)
    
    elif args.command == 'list':
        list_users_without_password()

if __name__ == '__main__':
    main()
