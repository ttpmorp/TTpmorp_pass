#!/usr/bin/env python3
"""
Script para adicionar usuários ao ttpmorp_pass via linha de comando
"""

import os
import sys
import argparse

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from dotenv import load_dotenv
from app import create_app, db
from app.models.user import User

def add_user(username, email, employee_id=None, department=None, role='user'):
    """
    Adicionar novo usuário ao banco de dados
    
    Args:
        username: Nome de usuário
        email: Email do usuário
        employee_id: ID do funcionário (opcional)
        department: Departamento (opcional)
        role: Papel do usuário (padrão: 'user')
    """
    app = create_app()
    
    with app.app_context():
        # Verificar se usuário já existe
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            print(f"Erro: Usuário '{username}' já existe!")
            return False
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            print(f"Erro: Email '{email}' já está em uso!")
            return False
        
        # Criar novo usuário
        new_user = User(
            username=username,
            email=email,
            employee_id=employee_id,
            department=department,
            role=role
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        print(f"Usuário criado com sucesso!")
        print(f"\n Detalhes do usuário:")
        print(f"   ID: {new_user.id}")
        print(f"   Username: {new_user.username}")
        print(f"   Email: {new_user.email}")
        print(f"   Employee ID: {new_user.employee_id or 'N/A'}")
        print(f"   Department: {new_user.department or 'N/A'}")
        print(f"   Role: {new_user.role}")
        print(f"   Active: {new_user.is_active}")
        print(f"\n Credenciais para login:")
        print(f"   Usuário: {username}")
        print(f"   Senha: (igual ao username para primeiro acesso)")
        print(f"\n  IMPORTANTE: O usuário deve alterar a senha após o primeiro login!")
        
        return True

def list_users():
    """Listar todos os usuários do sistema"""
    app = create_app()
    
    with app.app_context():
        users = User.query.order_by(User.username).all()
        
        if not users:
            print("\n Nenhum usuário encontrado no sistema.")
            return
        
        print(f"\n Total de usuários: {len(users)}\n")
        print("=" * 80)
        
        for user in users:
            print(f"\n ID: {user.id}")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Employee ID: {user.employee_id or 'N/A'}")
            print(f"   Department: {user.department or 'N/A'}")
            print(f"   Role: {user.role}")
            print(f"   Active: {'Sim' if user.is_active else 'Não'}")
            print(f"   Created: {user.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Last Login: {user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'Nunca'}")
            print("-" * 80)

def delete_user(user_id):
    """Excluir um usuário pelo ID"""
    app = create_app()
    
    with app.app_context():
        user = User.query.get(user_id)
        
        if not user:
            print(f"Erro: Usuário com ID {user_id} não encontrado!")
            return False
        
        if user.username == 'admin':
            print(f"Erro: Não é possível excluir o usuário admin principal!")
            return False
        
        username = user.username
        db.session.delete(user)
        db.session.commit()
        
        print(f"Usuário '{username}' (ID: {user_id}) excluído com sucesso!")
        return True

def main():
    """Função principal"""
    parser = argparse.ArgumentParser(
        description='ttpmorp_pass - Gerenciamento de Usuários',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Adicionar um usuário comum
  python add_user.py add --username joao --email joao@empresa.com --department TI

  # Adicionar um administrador
  python add_user.py add --username admin2 --email admin2@empresa.com --role admin

  # Listar todos os usuários
  python add_user.py list

  # Excluir um usuário
  python add_user.py delete --id 5
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comando a executar')
    
    # Comando: add
    add_parser = subparsers.add_parser('add', help='Adicionar novo usuário')
    add_parser.add_argument('--username', required=True, help='Nome de usuário')
    add_parser.add_argument('--email', required=True, help='Email do usuário')
    add_parser.add_argument('--employee-id', help='ID do funcionário')
    add_parser.add_argument('--department', help='Departamento')
    add_parser.add_argument('--role', choices=['user', 'admin'], default='user',
                           help='Papel do usuário (padrão: user)')
    
    # Comando: list
    subparsers.add_parser('list', help='Listar todos os usuários')
    
    # Comando: delete
    delete_parser = subparsers.add_parser('delete', help='Excluir usuário')
    delete_parser.add_argument('--id', type=int, required=True, help='ID do usuário a excluir')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    print("=" * 80)
    print("ttpmorp_pass - Gerenciamento de Usuários")
    print("=" * 80)
    
    if args.command == 'add':
        add_user(
            username=args.username,
            email=args.email,
            employee_id=args.employee_id,
            department=args.department,
            role=args.role
        )
    
    elif args.command == 'list':
        list_users()
    
    elif args.command == 'delete':
        delete_user(args.id)

if __name__ == '__main__':
    main()
