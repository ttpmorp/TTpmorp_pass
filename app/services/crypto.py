"""
Serviço de Criptografia - Criptografia/Descriptografia AES-256
"""

import base64
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

class CryptoService:
    """Serviço para criptografar e descriptografar senhas usando AES-256"""
    
    def __init__(self, key=None):
        """Inicializar com chave de criptografia"""
        if key is None:
            key = os.environ.get('ENCRYPTION_KEY', 'ttpmorp_pass-encryption-key-32bytes!')
        
        # Garantir que a chave tenha 32 bytes para AES-256
        if isinstance(key, str):
            key = key.encode('utf-8')
        
        # Usar PBKDF2 para derivar uma chave adequada
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'ttpmorp_pass_salt_2024',  # Em produção, use um salt aleatório armazenado com segurança
            iterations=100000,
            backend=default_backend()
        )
        derived_key = base64.urlsafe_b64encode(kdf.derive(key))
        self.cipher = Fernet(derived_key)
    
    def encrypt(self, plaintext):
        """
        Criptografar senha em texto plano
        
        Args:
            plaintext: String para criptografar
            
        Retorna:
            tuple: (encrypted_data, iv) - ambos codificados em base64
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
        
        encrypted = self.cipher.encrypt(plaintext)
        # Fernet já inclui IV no token, então retornamos como está
        return base64.b64encode(encrypted).decode('utf-8'), None
    
    def decrypt(self, encrypted_data, iv=None):
        """
        Descriptografar senha criptografada
        
        Args:
            encrypted_data: String criptografada codificada em base64
            iv: Não usado com Fernet (incluído no token)
            
        Retorna:
            str: Texto plano descriptografado
        """
        try:
            encrypted_bytes = base64.b64decode(encrypted_data)
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Falha na descriptografia: {str(e)}")
    
    @staticmethod
    def generate_secure_password(length=16):
        """
        Gerar uma senha segura aleatória
        
        Args:
            length: Comprimento da senha a ser gerada
            
        Retorna:
            str: Senha gerada
        """
        import secrets
        import string
        
        alphabet = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        return password
    
    @staticmethod
    def hash_token(token):
        """
        Fazer hash de um token para armazenamento (usando SHA-256)
        
        Args:
            token: String do token para fazer hash
            
        Retorna:
            str: Token com hash
        """
        import hashlib
        return hashlib.sha256(token.encode('utf-8')).hexdigest()
