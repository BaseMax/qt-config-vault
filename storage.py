"""
Storage backend for Qt Config Vault
Handles saving and loading vault data with encryption
"""

import json
import os
from typing import Optional
from pathlib import Path

from encryption import EncryptionManager
from models import Vault


class VaultStorage:
    """Manages persistent storage of vault data"""
    
    def __init__(self, vault_path: str = None):
        """
        Initialize vault storage
        
        Args:
            vault_path: Path to vault file (default: ~/.config_vault.json)
        """
        if vault_path is None:
            home = Path.home()
            vault_path = str(home / '.config_vault.json')
        
        self.vault_path = vault_path
        self.encryption_manager = EncryptionManager()
    
    def vault_exists(self) -> bool:
        """Check if vault file exists"""
        return os.path.exists(self.vault_path)
    
    def create_vault(self, password: str) -> Vault:
        """
        Create a new vault
        
        Args:
            password: Master password for the vault
            
        Returns:
            New Vault instance
        """
        password_hash = self.encryption_manager.hash_password(password)
        vault = Vault(password_hash=password_hash)
        return vault
    
    def save_vault(self, vault: Vault, password: str):
        """
        Save vault to disk with encryption
        
        Args:
            vault: Vault instance to save
            password: Master password for encryption
            
        Raises:
            ValueError: If password is incorrect
        """
        # Verify password
        if not self.encryption_manager.verify_password(password, vault.password_hash):
            raise ValueError("Invalid password")
        
        # Convert vault to JSON
        vault_dict = vault.to_dict()
        json_data = json.dumps(vault_dict, indent=2)
        
        # Encrypt the JSON data
        encrypted_data = self.encryption_manager.encrypt(json_data, password)
        
        # Save to file
        with open(self.vault_path, 'w') as f:
            f.write(encrypted_data)
    
    def load_vault(self, password: str) -> Vault:
        """
        Load vault from disk and decrypt
        
        Args:
            password: Master password for decryption
            
        Returns:
            Decrypted Vault instance
            
        Raises:
            FileNotFoundError: If vault file doesn't exist
            ValueError: If password is incorrect or data is corrupted
        """
        if not self.vault_exists():
            raise FileNotFoundError("Vault file not found")
        
        # Read encrypted data
        with open(self.vault_path, 'r') as f:
            encrypted_data = f.read()
        
        # Decrypt the data
        try:
            json_data = self.encryption_manager.decrypt(encrypted_data, password)
        except ValueError as e:
            raise ValueError("Failed to decrypt vault: Invalid password") from e
        
        # Parse JSON and create vault
        vault_dict = json.loads(json_data)
        vault = Vault.from_dict(vault_dict)
        
        # Verify password hash
        if not self.encryption_manager.verify_password(password, vault.password_hash):
            raise ValueError("Password verification failed")
        
        return vault
    
    def export_profile(self, vault: Vault, profile_name: str, 
                      export_path: str, password: str):
        """
        Export a single profile to a file
        
        Args:
            vault: Vault instance
            profile_name: Name of profile to export
            export_path: Path to export file
            password: Password for encryption
        """
        profile = vault.get_profile(profile_name)
        if not profile:
            raise ValueError(f"Profile '{profile_name}' not found")
        
        # Convert profile to JSON
        profile_dict = profile.to_dict()
        json_data = json.dumps(profile_dict, indent=2)
        
        # Encrypt the data
        encrypted_data = self.encryption_manager.encrypt(json_data, password)
        
        # Save to file
        with open(export_path, 'w') as f:
            f.write(encrypted_data)
    
    def import_profile(self, import_path: str, password: str) -> dict:
        """
        Import a profile from a file
        
        Args:
            import_path: Path to import file
            password: Password for decryption
            
        Returns:
            Profile dictionary
            
        Raises:
            FileNotFoundError: If import file doesn't exist
            ValueError: If decryption fails
        """
        if not os.path.exists(import_path):
            raise FileNotFoundError("Import file not found")
        
        # Read encrypted data
        with open(import_path, 'r') as f:
            encrypted_data = f.read()
        
        # Decrypt the data
        try:
            json_data = self.encryption_manager.decrypt(encrypted_data, password)
        except ValueError as e:
            raise ValueError("Failed to decrypt profile: Invalid password") from e
        
        # Parse JSON
        profile_dict = json.loads(json_data)
        return profile_dict
    
    def export_vault_plaintext(self, vault: Vault, export_path: str, password: str):
        """
        Export entire vault as plaintext JSON (for backup/debugging)
        
        Args:
            vault: Vault instance
            export_path: Path to export file
            password: Password for verification
            
        Raises:
            ValueError: If password is incorrect
        """
        # Verify password
        if not self.encryption_manager.verify_password(password, vault.password_hash):
            raise ValueError("Invalid password")
        
        # Convert to JSON (without password hash for security)
        vault_dict = vault.to_dict()
        vault_dict.pop('password_hash', None)  # Don't export password hash
        
        # Save as plaintext JSON
        with open(export_path, 'w') as f:
            json.dump(vault_dict, f, indent=2)
    
    def change_password(self, vault: Vault, old_password: str, new_password: str):
        """
        Change the master password
        
        Args:
            vault: Vault instance
            old_password: Current password
            new_password: New password
            
        Raises:
            ValueError: If old password is incorrect
        """
        # Verify old password
        if not self.encryption_manager.verify_password(old_password, vault.password_hash):
            raise ValueError("Invalid current password")
        
        # Update password hash
        vault.password_hash = self.encryption_manager.hash_password(new_password)
        
        # Save vault with new password
        self.save_vault(vault, new_password)
