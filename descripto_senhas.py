#!/usr/bin/env python3
"""
Script para descriptografar senhas do banco de dados ArcVault
"""

import os
import sys
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app.services.crypto import CryptoService, DEFAULT_ENCRYPTION_KEY, LEGACY_ENCRYPTION_KEY  # noqa: E402


def decrypt_password(encrypted_data, crypto_service):
    """
    Descriptografar uma senha (tenta a chave ativa e a legada)

    Args:
        encrypted_data: Dados criptografados em base64
        crypto_service: Instancia do CryptoService

    Returns:
        str: Senha descriptografada
    """
    try:
        return crypto_service.decrypt(encrypted_data)
    except Exception as e:
        return f"Erro na descriptografia: {str(e)}"


def list_all_passwords(db_path, crypto_service):
    """
    Listar todas as senhas do banco de dados

    Args:
        db_path: Caminho para o banco SQLite
        crypto_service: Instancia do CryptoService
    """
    if not os.path.exists(db_path):
        print(f"Banco de dados não encontrado: {db_path}")
        return

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        query = """
            SELECT
                p.id,
                p.site_name,
                p.site_url,
                p.username_credential,
                p.encrypted_password,
                p.created_at,
                s.name
            FROM passwords p
            JOIN sectors s ON p.sector_id = s.id
            ORDER BY p.site_name
        """

        cursor.execute(query)
        passwords = cursor.fetchall()

        if not passwords:
            print("\nNenhuma credencial encontrada no banco de dados.")
            return

        print(f"\nTotal de credenciais encontradas: {len(passwords)}\n")
        print("=" * 80)

        for pwd in passwords:
            pwd_id, site_name, site_url, username, encrypted, created_at, sector_name = pwd

            print(f"\nID: {pwd_id}")
            print(f"Site: {site_name}")
            print(f"URL: {site_url or 'N/A'}")
            print(f"Usuário: {username or 'N/A'}")
            print(f"Criado em: {created_at}")
            print(f"Setor: {sector_name}")

            print(f"Senha Descriptografada: {decrypt_password(encrypted, crypto_service)}")
            print("-" * 80)

        conn.close()

    except Exception as e:
        print(f"Erro ao acessar banco de dados: {str(e)}")


def main():
    """Função principal"""
    print("=" * 80)
    print("ArcVault - Ferramenta de Descriptografia de Credenciais")
    print("=" * 80)

    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
    instance_dir = os.path.join(backend_dir, 'instance')

    # ArcVault por padrao, com fallback automatico para o banco legado
    db_path = os.path.join(instance_dir, 'arcvault.db')
    legacy_db_path = os.path.join(instance_dir, 'faccpass.db')
    if not os.path.exists(db_path) and os.path.exists(legacy_db_path):
        db_path = legacy_db_path

    # Obter chave de criptografia do .env
    env_file = os.path.join(backend_dir, '.env')
    encryption_key = DEFAULT_ENCRYPTION_KEY
    legacy_key = LEGACY_ENCRYPTION_KEY

    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('ENCRYPTION_KEY='):
                    encryption_key = line.split('=', 1)[1].strip()
                elif line.startswith('LEGACY_ENCRYPTION_KEY='):
                    legacy_key = line.split('=', 1)[1].strip()

    crypto_service = CryptoService(key=encryption_key, legacy_key=legacy_key)

    print(f"\nBanco de dados: {db_path}")
    print(f"Chave de criptografia: {encryption_key[:10]}...")

    list_all_passwords(db_path, crypto_service)

    print("\nProcesso concluído!")


if __name__ == '__main__':
    main()
