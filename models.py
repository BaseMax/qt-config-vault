"""
Data models for Qt Config Vault
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from datetime import datetime


@dataclass
class ConfigEntry:
    """Represents a single configuration key-value pair"""
    key: str
    value: str
    is_secret: bool = False  # Whether this is a secret (masked in UI)
    environment: str = "default"  # dev, staging, prod, or default
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ConfigEntry':
        """Create from dictionary"""
        return cls(**data)


@dataclass
class Profile:
    """Represents a profile containing multiple configurations"""
    name: str
    description: str = ""
    configs: Dict[str, ConfigEntry] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_config(self, entry: ConfigEntry):
        """Add or update a configuration entry"""
        self.configs[entry.key] = entry
        self.updated_at = datetime.now().isoformat()
    
    def remove_config(self, key: str):
        """Remove a configuration entry"""
        if key in self.configs:
            del self.configs[key]
            self.updated_at = datetime.now().isoformat()
    
    def get_config(self, key: str) -> Optional[ConfigEntry]:
        """Get a configuration entry by key"""
        return self.configs.get(key)
    
    def search_configs(self, query: str, environment: str = None) -> List[ConfigEntry]:
        """
        Search for configurations matching the query
        
        Args:
            query: Search term (searches in keys and values)
            environment: Optional environment filter
            
        Returns:
            List of matching ConfigEntry objects
        """
        results = []
        query_lower = query.lower()
        
        for entry in self.configs.values():
            # Filter by environment if specified
            if environment and entry.environment != environment:
                continue
            
            # Search in key and value
            if (query_lower in entry.key.lower() or 
                query_lower in entry.value.lower()):
                results.append(entry)
        
        return results
    
    def get_by_environment(self, environment: str) -> List[ConfigEntry]:
        """Get all configurations for a specific environment"""
        return [entry for entry in self.configs.values() 
                if entry.environment == environment]
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'name': self.name,
            'description': self.description,
            'configs': {k: v.to_dict() for k, v in self.configs.items()},
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Profile':
        """Create from dictionary"""
        configs = {k: ConfigEntry.from_dict(v) 
                  for k, v in data.get('configs', {}).items()}
        return cls(
            name=data['name'],
            description=data.get('description', ''),
            configs=configs,
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat())
        )


@dataclass
class Vault:
    """Main vault containing all profiles"""
    password_hash: str
    profiles: Dict[str, Profile] = field(default_factory=dict)
    active_profile: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_profile(self, profile: Profile):
        """Add a new profile"""
        self.profiles[profile.name] = profile
        if self.active_profile is None:
            self.active_profile = profile.name
        self.updated_at = datetime.now().isoformat()
    
    def remove_profile(self, name: str):
        """Remove a profile"""
        if name in self.profiles:
            del self.profiles[name]
            if self.active_profile == name:
                self.active_profile = list(self.profiles.keys())[0] if self.profiles else None
            self.updated_at = datetime.now().isoformat()
    
    def get_profile(self, name: str) -> Optional[Profile]:
        """Get a profile by name"""
        return self.profiles.get(name)
    
    def get_active_profile(self) -> Optional[Profile]:
        """Get the currently active profile"""
        if self.active_profile:
            return self.profiles.get(self.active_profile)
        return None
    
    def set_active_profile(self, name: str):
        """Set the active profile"""
        if name in self.profiles:
            self.active_profile = name
            self.updated_at = datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'password_hash': self.password_hash,
            'profiles': {k: v.to_dict() for k, v in self.profiles.items()},
            'active_profile': self.active_profile,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Vault':
        """Create from dictionary"""
        profiles = {k: Profile.from_dict(v) 
                   for k, v in data.get('profiles', {}).items()}
        return cls(
            password_hash=data['password_hash'],
            profiles=profiles,
            active_profile=data.get('active_profile'),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat())
        )
