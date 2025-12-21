#!/usr/bin/env python3
"""
Quick Start Example for Qt Config Vault

This script demonstrates how to use the Qt Config Vault programmatically.
For the GUI application, simply run: python main.py
"""

from storage import VaultStorage
from models import Vault, Profile, ConfigEntry

def example_usage():
    """Demonstrate basic vault operations"""
    
    print("Qt Config Vault - Programmatic Usage Example")
    print("=" * 60)
    
    # Initialize storage
    storage = VaultStorage("example_vault.json")
    
    # Create a new vault with a password
    password = "my_secure_password_123"
    vault = storage.create_vault(password)
    print("✓ Created new vault")
    
    # Create a profile
    dev_profile = Profile(
        name="Development",
        description="Development environment configurations"
    )
    
    # Add some configurations
    dev_profile.add_config(ConfigEntry(
        key="DATABASE_URL",
        value="postgresql://localhost:5432/dev_db",
        is_secret=False,
        environment="development"
    ))
    
    dev_profile.add_config(ConfigEntry(
        key="API_KEY",
        value="sk_test_1234567890",
        is_secret=True,
        environment="development"
    ))
    
    dev_profile.add_config(ConfigEntry(
        key="REDIS_HOST",
        value="localhost",
        is_secret=False,
        environment="development"
    ))
    
    print(f"✓ Created profile: {dev_profile.name}")
    print(f"  - Configurations: {len(dev_profile.configs)}")
    
    # Add profile to vault
    vault.add_profile(dev_profile)
    
    # Create another profile
    prod_profile = Profile(
        name="Production",
        description="Production environment configurations"
    )
    
    prod_profile.add_config(ConfigEntry(
        key="DATABASE_URL",
        value="postgresql://prod.example.com:5432/prod_db",
        is_secret=False,
        environment="production"
    ))
    
    prod_profile.add_config(ConfigEntry(
        key="API_KEY",
        value="sk_live_secretkey",
        is_secret=True,
        environment="production"
    ))
    
    vault.add_profile(prod_profile)
    print(f"✓ Created profile: {prod_profile.name}")
    
    # Save vault (encrypted)
    storage.save_vault(vault, password)
    print(f"✓ Vault saved (encrypted)")
    
    # Load vault
    loaded_vault = storage.load_vault(password)
    print(f"✓ Vault loaded successfully")
    print(f"  - Total profiles: {len(loaded_vault.profiles)}")
    
    # Get active profile
    active = loaded_vault.get_active_profile()
    print(f"✓ Active profile: {active.name}")
    print(f"  - Configurations: {len(active.configs)}")
    
    # Search for configurations
    search_results = active.search_configs("database")
    print(f"✓ Search results for 'database': {len(search_results)} found")
    for result in search_results:
        print(f"  - {result.key}: {result.value}")
    
    # Get configurations by environment
    dev_configs = active.get_by_environment("development")
    print(f"✓ Development configs: {len(dev_configs)}")
    
    # Export a profile
    storage.export_profile(loaded_vault, "Production", "production.vault", password)
    print("✓ Exported 'Production' profile")
    
    # Import the profile
    imported_dict = storage.import_profile("production.vault", password)
    imported_profile = Profile.from_dict(imported_dict)
    print(f"✓ Imported profile: {imported_profile.name}")
    
    # Clean up example files
    import os
    os.remove("example_vault.json")
    os.remove("production.vault")
    print("\n✓ Example completed successfully!")
    print("\nTo use the GUI application, run: python main.py")

if __name__ == "__main__":
    example_usage()
