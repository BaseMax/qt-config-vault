"""
Encryption module for Qt Config Vault
Provides AES-256 encryption for sensitive data
"""

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import os
import base64
import hashlib


class EncryptionManager:
    """Handles encryption and decryption of vault data"""
    
    def __init__(self):
        self.backend = default_backend()
    
    def derive_key(self, password: str, salt: bytes) -> bytes:
        """
        Derive a 256-bit encryption key from password using PBKDF2
        
        Args:
            password: Master password
            salt: Random salt for key derivation
            
        Returns:
            32-byte encryption key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=self.backend
        )
        return kdf.derive(password.encode('utf-8'))
    
    def encrypt(self, data: str, password: str) -> str:
        """
        Encrypt data using AES-256-GCM
        
        Args:
            data: Plain text data to encrypt
            password: Master password
            
        Returns:
            Base64 encoded encrypted data with salt and nonce
        """
        # Generate random salt and nonce
        salt = os.urandom(16)
        nonce = os.urandom(12)
        
        # Derive encryption key
        key = self.derive_key(password, salt)
        
        # Encrypt data using AES-256-GCM
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(nonce),
            backend=self.backend
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(data.encode('utf-8')) + encryptor.finalize()
        
        # Combine salt, nonce, tag, and ciphertext
        encrypted_data = salt + nonce + encryptor.tag + ciphertext
        
        # Return base64 encoded
        return base64.b64encode(encrypted_data).decode('utf-8')
    
    def decrypt(self, encrypted_data: str, password: str) -> str:
        """
        Decrypt data using AES-256-GCM
        
        Args:
            encrypted_data: Base64 encoded encrypted data
            password: Master password
            
        Returns:
            Decrypted plain text
            
        Raises:
            ValueError: If decryption fails (wrong password or corrupted data)
        """
        try:
            # Decode from base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Extract components
            salt = encrypted_bytes[:16]
            nonce = encrypted_bytes[16:28]
            tag = encrypted_bytes[28:44]
            ciphertext = encrypted_bytes[44:]
            
            # Derive encryption key
            key = self.derive_key(password, salt)
            
            # Decrypt data
            cipher = Cipher(
                algorithms.AES(key),
                modes.GCM(nonce, tag),
                backend=self.backend
            )
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            return plaintext.decode('utf-8')
        except Exception as e:
            raise ValueError("Decryption failed: Invalid password or corrupted data") from e
    
    def hash_password(self, password: str) -> str:
        """
        Create a hash of the password for verification
        
        Args:
            password: Password to hash
            
        Returns:
            Hex encoded hash
        """
        return hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash
        
        Args:
            password: Password to verify
            password_hash: Expected hash
            
        Returns:
            True if password matches
        """
        return self.hash_password(password) == password_hash
