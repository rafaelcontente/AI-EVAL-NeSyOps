"""Configuration management for AI EVAL NeSyOps.

Supports multiple LLM providers with secure API key management.
"""

import os
import json
from dataclasses import dataclass, field
from typing import Dict, Optional, List
from pathlib import Path


@dataclass
class ProviderConfig:
    """Configuration for a single LLM provider."""
    
    name: str
    type: str  # "openai", "anthropic", "ollama", "custom"
    enabled: bool = True
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None
    timeout: int = 30
    max_tokens: int = 2000
    temperature: float = 0.7
    extra_params: Dict = field(default_factory=dict)
    
    def get_api_key(self) -> str:
        """Get API key from environment variable or config."""
        if self.api_key:
            return self.api_key
        
        # Try environment variable
        env_var = f"{self.name.upper()}_API_KEY"
        api_key = os.getenv(env_var)
        
        if not api_key:
            raise ValueError(
                f"No API key found for {self.name}. "
                f"Set {env_var} environment variable or configure in config file."
            )
        
        return api_key
    
    def validate(self) -> bool:
        """Validate provider configuration."""
        if not self.enabled:
            return True
        
        if self.type in ["openai", "anthropic"]:
            try:
                self.get_api_key()
                return True
            except ValueError:
                return False
        
        return True


@dataclass
class AIConfig:
    """Main configuration for AI EVAL."""
    
    providers: Dict[str, ProviderConfig] = field(default_factory=dict)
    default_provider: str = "openai"
    fallback_provider: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'AIConfig':
        """Create config from dictionary."""
        providers = {}
        
        for name, provider_data in data.get('providers', {}).items():
            providers[name] = ProviderConfig(
                name=name,
                type=provider_data.get('type', name),
                enabled=provider_data.get('enabled', True),
                api_key=provider_data.get('api_key'),
                base_url=provider_data.get('base_url'),
                model=provider_data.get('model'),
                timeout=provider_data.get('timeout', 30),
                max_tokens=provider_data.get('max_tokens', 2000),
                temperature=provider_data.get('temperature', 0.7),
                extra_params=provider_data.get('extra_params', {})
            )
        
        return cls(
            providers=providers,
            default_provider=data.get('default_provider', 'openai'),
            fallback_provider=data.get('fallback_provider')
        )
    
    @classmethod
    def from_file(cls, path: str) -> 'AIConfig':
        """Load config from JSON file."""
        with open(path) as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    @classmethod
    def from_env(cls) -> 'AIConfig':
        """Create config from environment variables.
        
        Environment variables:
            OPENAI_API_KEY: OpenAI API key
            ANTHROPIC_API_KEY: Anthropic API key
            OLLAMA_BASE_URL: Ollama server URL (default: http://localhost:11434)
            DEFAULT_PROVIDER: Default provider (openai, anthropic, ollama)
        """
        providers = {}
        
        # OpenAI
        if os.getenv('OPENAI_API_KEY'):
            providers['openai'] = ProviderConfig(
                name='openai',
                type='openai',
                enabled=True,
                model=os.getenv('OPENAI_MODEL', 'gpt-4')
            )
        
        # Anthropic
        if os.getenv('ANTHROPIC_API_KEY'):
            providers['anthropic'] = ProviderConfig(
                name='anthropic',
                type='anthropic',
                enabled=True,
                model=os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')
            )
        
        # Ollama
        ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        providers['ollama'] = ProviderConfig(
            name='ollama',
            type='ollama',
            enabled=True,
            base_url=ollama_url,
            model=os.getenv('OLLAMA_MODEL', 'llama3.2')
        )
        
        default_provider = os.getenv('DEFAULT_PROVIDER', 'openai')
        
        return cls(
            providers=providers,
            default_provider=default_provider,
            fallback_provider='ollama'  # Fallback to local Ollama
        )
    
    def save(self, path: str):
        """Save config to JSON file."""
        data = {
            'providers': {
                name: {
                    'type': p.type,
                    'enabled': p.enabled,
                    'base_url': p.base_url,
                    'model': p.model,
                    'timeout': p.timeout,
                    'max_tokens': p.max_tokens,
                    'temperature': p.temperature,
                    'extra_params': p.extra_params
                }
                for name, p in self.providers.items()
            },
            'default_provider': self.default_provider,
            'fallback_provider': self.fallback_provider
        }
        
        # Don't save API keys to file (security)
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_provider(self, name: Optional[str] = None) -> ProviderConfig:
        """Get provider by name or default."""
        if name is None:
            name = self.default_provider
        
        if name not in self.providers:
            raise ValueError(f"Provider '{name}' not configured")
        
        provider = self.providers[name]
        
        if not provider.enabled:
            if self.fallback_provider and self.fallback_provider in self.providers:
                return self.providers[self.fallback_provider]
            raise ValueError(f"Provider '{name}' is disabled and no fallback available")
        
        return provider
    
    def list_providers(self) -> List[str]:
        """List all configured providers."""
        return [
            name for name, p in self.providers.items()
            if p.enabled and p.validate()
        ]
