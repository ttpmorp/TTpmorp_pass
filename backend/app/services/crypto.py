"""
Serviço de Criptografia - Criptografia/Descriptografia AES-256 (Fernet)
"""

import base64
import os
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

# Chave padrao do ArcVault (producao: defina via variavel de ambiente)
DEFAULT_ENCRYPTION_KEY = 'arcvault-encryption-key-32bytes!'

# Chave legada do FaccPass, mantida para que credenciais ja criptografadas
# continuem legiveis apos a migracao de marca. Remova apos recriptografar tudo.
LEGACY_ENCRYPTION_KEY = 'faccpass-encryption-key-32bytes!'

# Salt do PBKDF2. O VALOR e mantido propositalmente: alterar o salt invalida
# todo conteudo criptografado existente no banco.
KDF_SALT = b'faccpass_salt_2024'

KDF_ITERATIONS = 100000


class CryptoService:
    """Criptografa e descriptografa credenciais usando AES-256 (Fernet)"""

    def __init__(self, key=None, legacy_key=None):
        """Inicializa com a chave de criptografia (e opcionalmente a legada)"""
        if key is None:
            key = os.environ.get('ENCRYPTION_KEY', DEFAULT_ENCRYPTION_KEY)

        if legacy_key is None:
            legacy_key = os.environ.get('LEGACY_ENCRYPTION_KEY', LEGACY_ENCRYPTION_KEY)

        self.cipher = self._build_cipher(key)

        # Cipher legado, montado apenas quando a chave difere da atual
        self.legacy_cipher = None
        if legacy_key and legacy_key != key:
            self.legacy_cipher = self._build_cipher(legacy_key)

    @staticmethod
    def _build_cipher(key):
        """Deriva uma chave AES-256 a partir de uma senha usando PBKDF2-HMAC-SHA256"""
        if isinstance(key, str):
            key = key.encode('utf-8')

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=KDF_SALT,
            iterations=KDF_ITERATIONS,
            backend=default_backend()
        )
        derived_key = base64.urlsafe_b64encode(kdf.derive(key))
        return Fernet(derived_key)

    def encrypt(self, plaintext):
        """
        Criptografa senha em texto plano

        Args:
            plaintext: String para criptografar

        Retorna:
            tuple: (encrypted_data, iv) - ambos codificados em base64
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')

        encrypted = self.cipher.encrypt(plaintext)
        # Fernet ja inclui IV no token, entao retornamos como esta
        return base64.b64encode(encrypted).decode('utf-8'), None

    def decrypt(self, encrypted_data, iv=None):
        """
        Descriptografa senha criptografada

        Tenta a chave ativa e, em caso de falha, a chave legada — o que
        permite trocar a ENCRYPTION_KEY sem perder credenciais antigas.

        Args:
            encrypted_data: String criptografada codificada em base64
            iv: Nao usado com Fernet (incluido no token)

        Retorna:
            str: Texto plano descriptografado
        """
        try:
            encrypted_bytes = base64.b64decode(encrypted_data)
        except Exception as e:
            raise ValueError(f"Formato de dado criptografado invalido: {str(e)}")

        try:
            return self.cipher.decrypt(encrypted_bytes).decode('utf-8')
        except (InvalidToken, ValueError, TypeError):
            pass

        if self.legacy_cipher is not None:
            try:
                return self.legacy_cipher.decrypt(encrypted_bytes).decode('utf-8')
            except (InvalidToken, ValueError, TypeError):
                pass

        raise ValueError("Falha na descriptografia: credencial invalida ou chave diferente")

    @staticmethod
    def generate_secure_password(length=16):
        """
        Gera uma senha segura aleatoria

        Args:
            length: Comprimento da senha a ser gerada

        Retorna:
            str: Texto plano descriptografado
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
