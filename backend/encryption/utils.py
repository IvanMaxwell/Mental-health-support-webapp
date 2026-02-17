"""
Fernet-based encryption utilities for SERENOVA.
Section 6.1: Encryption Architecture
"""
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64


class VaultEncryption:
    """
    Encryption utilities for journal entries.
    Uses Fernet (symmetric encryption) with key derived from vault password.
    """
    
    @staticmethod
    def derive_key_from_hash(vault_password_hash: str, salt: bytes = b'serenova_salt_v1') -> bytes:
        """
        Derive Fernet key from vault password hash.
        Section 6.1: Key is derived from vault_password, never stored.
        
        Args:
            vault_password_hash: The client-side hashed vault password
            salt: Salt for key derivation (static for simplicity)
        
        Returns:
            Fernet key (bytes)
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(vault_password_hash.encode()))
        return key
    
    @staticmethod
    def encrypt(plaintext: str, vault_password_hash: str) -> str:
        """
        Encrypt plaintext using vault password hash.
        
        Args:
            plaintext: The content to encrypt
            vault_password_hash: The client-side hashed vault password
        
        Returns:
            Encrypted content (base64 string)
        """
        key = VaultEncryption.derive_key_from_hash(vault_password_hash)
        fernet = Fernet(key)
        encrypted = fernet.encrypt(plaintext.encode())
        return encrypted.decode()
    
    @staticmethod
    def decrypt(encrypted: str, vault_password_hash: str) -> str:
        """
        Decrypt content using vault password hash.
        
        Args:
            encrypted: The encrypted content (base64 string)
            vault_password_hash: The client-side hashed vault password
        
        Returns:
            Decrypted plaintext
        
        Raises:
            cryptography.fernet.InvalidToken: If password is wrong
        """
        key = VaultEncryption.derive_key_from_hash(vault_password_hash)
        fernet = Fernet(key)
        decrypted = fernet.decrypt(encrypted.encode())
        return decrypted.decode()
