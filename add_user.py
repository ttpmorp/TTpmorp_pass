#!/usr/bin/env python3
import os
import sys
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from dotenv import load_dotenv
from app import create_app, db
from app.models.user import User
from app.models.sector import Sector

def add_user(username, email, sector_name=None, role='viewer'):
    app = create_app()

    with app.app_context():
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            print(f"Erro: Usuário '{username}' já existe!")
            return False

        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            print(f"Erro: Email '{email}' já está em uso!")
            return False

        sector = None
        if sector_name:
            sector = Sector.query.filter_by(name=sector_name).first()
            if not sector:
                print(f"Erro: Setor '{sector_name}' não encontrado. Crie-o primeiro.")
                return False

        new_user = User(
            username=username,
            email=email,
            sector_id=sector.id if sector else None,
            role=role
        )

        db.session.add(new_user)
        db.session.commit()

        print(f"Usuário criado com sucesso!")
        print(f"\n Detalhes do usuário:")
        print(f"   ID: {new_user.id}")
        print(f"   Username: {new_user.username}")
        print(f"   Email: {new_user.email}")
        print(f"   Setor: {sector.name if sector else 'N/A'}")
        print(f"   Role: {new_user.role}")
        print(f"   Active: {new_user.is_active}")
        print(f"\n Credenciais para login:")
        print(f"   Usuário: {username}")
        print(f"   Senha: (igual ao username para primeiro acesso)")
        print(f"\n  IMPORTANTE: O usuário deve alterar a senha após o primeiro login!")

        return True

def list_users():
    app = create_app()

    with app.app_context():
        users = User.query.order_by(User.username).all()

        if not users:
            print("\n Nenhum usuário encontrado no sistema.")
            return

        print(f"\n Total de usuários: {len(users)}\n")
        print("=" * 80)

        for user in users:
            sector_name = user.sector.name if user.sector else 'N/A'
            print(f"\n ID: {user.id}")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Setor: {sector_name}")
            print(f"   Role: {user.role}")
            print(f"   Active: {'Sim' if user.is_active else 'Não'}")
            print(f"   Created: {user.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"   Last Login: {user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'Nunca'}")
            print("-" * 80)

def delete_user(user_id):
    app = create_app()

    with app.app_context():
        user = User.query.get(user_id)

        if not user:
            print(f"Erro: Usuário com ID {user_id} não encontrado!")
            return False

        if user.username == 'admin' or user.role == 'superadmin':
            print(f"Erro: Não é possível excluir usuário superadmin!")
            return False

        username = user.username
        db.session.delete(user)
        db.session.commit()

        print(f"Usuário '{username}' (ID: {user_id}) excluído com sucesso!")
        return True

def main():
    parser = argparse.ArgumentParser(
        description='ArcVault - Gerenciamento de Usuários por Setor',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Adicionar um visualizador ao setor Compras
  python add_user.py add --username compras --email compras@empresa.com --sector Compras --role viewer

  # Adicionar um gestor ao setor Compras
  python add_user.py add --username compras.admin --email compras.admin@empresa.com --sector Compras --role admin

  # Listar todos os usuários
  python add_user.py list

  # Excluir um usuário
  python add_user.py delete --id 5
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Comando a executar')

    add_parser = subparsers.add_parser('add', help='Adicionar novo usuário')
    add_parser.add_argument('--username', required=True, help='Nome de usuário')
    add_parser.add_argument('--email', required=True, help='Email do usuário')
    add_parser.add_argument('--sector', help='Nome do setor')
    add_parser.add_argument('--role', choices=['viewer', 'admin', 'superadmin', 'mestre'], default='viewer',
                           help='Papel do usuário (padrão: viewer). "mestre" é o dono do setor de TI')

    subparsers.add_parser('list', help='Listar todos os usuários')

    delete_parser = subparsers.add_parser('delete', help='Excluir usuário')
    delete_parser.add_argument('--id', type=int, required=True, help='ID do usuário a excluir')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    print("=" * 80)
    print("ArcVault - Gerenciamento de Usuários por Setor")
    print("=" * 80)

    if args.command == 'add':
        add_user(
            username=args.username,
            email=args.email,
            sector_name=args.sector,
            role=args.role
        )

    elif args.command == 'list':
        list_users()

    elif args.command == 'delete':
        delete_user(args.id)

if __name__ == '__main__':
    main()
