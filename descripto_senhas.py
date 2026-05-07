#!/usr/bin/env python3
"""
Script para descriptografar senhas do banco de dados ttpmorp_pass
"""

import os
import sys
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64
import sqlite3

def decrypt_password(encrypted_data, encryption_key):
    """
    Descriptografar uma senha
    
    Args:
        encrypted_data: Dados criptografados em base64
        encryption_key: Chave de criptografia
    
    Returns:
        str: Senha descriptografada
    """
    try:
        # Preparar chave
        if isinstance(encryption_key, str):
            encryption_key = encryption_key.encode('utf-8')
        
        # Derivar chave usando PBKDF2
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'ttpmorp_pass_salt_2024',
            iterations=100000,
            backend=default_backend()
        )
        derived_key = base64.urlsafe_b64encode(kdf.derive(encryption_key))
        cipher = Fernet(derived_key)
        
        # Descriptografar
        encrypted_bytes = base64.b64decode(encrypted_data)
        decrypted = cipher.decrypt(encrypted_bytes)
        return decrypted.decode('utf-8')
    
    except Exception as e:
        return f"Erro na descriptografia: {str(e)}"

def list_all_passwords(db_path, encryption_key):
    """
    Listar todas as senhas do banco de dados
    
    Args:
        db_path: Caminho para o banco SQLite
        encryption_key: Chave de criptografia
    """
    if not os.path.exists(db_path):
        print(f"Banco de dados não encontrado: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Buscar todas as senhas
        query = """
            SELECT 
                p.id,
                p.site_name,
                p.site_url,
                p.username_credential,
                p.encrypted_password,
                p.created_at,
                u.username
            FROM passwords p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.site_name
        """
        
        cursor.execute(query)
        passwords = cursor.fetchall()
        
        if not passwords:
            print("\nNenhuma senha encontrada no banco de dados.")
            return
        
        print(f"\nTotal de senhas encontradas: {len(passwords)}\n")
        print("=" * 80)
        
        for pwd in passwords:
            pwd_id, site_name, site_url, username, encrypted, created_at, user = pwd
            
            print(f"\nID: {pwd_id}")
            print(f"Site: {site_name}")
            print(f"URL: {site_url or 'N/A'}")
            print(f"Usuário: {username or 'N/A'}")
            print(f"Criado em: {created_at}")
            print(f"Pertence a: {user}")
            
            # Descriptografar senha
            decrypted = decrypt_password(encrypted, encryption_key)
            print(f"Senha Descriptografada: {decrypted}")
            print("-" * 80)
        
        conn.close()
        
    except Exception as e:
        print(f"Erro ao acessar banco de dados: {str(e)}")

def main():
    """Função principal"""
    print("=" * 80)
    print("ttpmorp_pass - Ferramenta de Descriptografia de Senhas")
    print("=" * 80)
    
    # Configurações
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
    db_path = os.path.join(backend_dir, 'instance', 'ttpmorp_pass.db')
    
    # Obter chave de criptografia do .env
    env_file = os.path.join(backend_dir, '.env')
    encryption_key = 'ttpmorp_pass-encryption-key-32bytes!'  # Padrão
    
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('ENCRYPTION_KEY='):
                    encryption_key = line.split('=', 1)[1].strip()
                    break
    
    print(f"\nBanco de dados: {db_path}")
    print(f"Chave de criptografia: {encryption_key[:10]}...")
    
    # Listar e descriptografar senhas
    list_all_passwords(db_path, encryption_key)
    
    print("\nProcesso concluído!")

if __name__ == '__main__':
    main()
