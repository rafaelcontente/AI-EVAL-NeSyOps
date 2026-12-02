"""Provider router for multi-provider LLM support.

Routes requests to the appropriate LLM provider based on configuration.
"""

from typing import Optional, Dict, Any
from .config import AIConfig, ProviderConfig
from .llm import LLMClient


class ProviderRouter:
    """Routes LLM requests to appropriate providers."""
    
    def __init__(self, config: Optional[AIConfig] = None):
        """Initialize router with configuration.
        
        Args:
            config: AI configuration (loads from env if None)
        """
        self.config = config or AIConfig.from_env()
        self._clients: Dict[str, LLMClient] = {}
    
    def get_client(self, provider_name: Optional[str] = None) -> LLMClient:
        """Get LLM client for specified provider.
        
        Args:
            provider_name: Provider name (uses default if None)
        
        Returns:
            LLMClient instance
        """
        provider = self.config.get_provider(provider_name)
        
        # Cache clients
        cache_key = f"{provider.name}:{provider.model}"
        if cache_key not in self._clients:
            self._clients[cache_key] = self._create_client(provider)
        
        return self._clients[cache_key]
    
    def _create_client(self, provider: ProviderConfig) -> LLMClient:
        """Create LLM client from provider config."""
        if provider.type == 'openai':
            api_key = provider.get_api_key()
            return LLMClient.from_provider(
                'openai',
                model=provider.model or 'gpt-4',
                api_key=api_key,
                base_url=provider.base_url or 'https://api.openai.com/v1'
            )
        
        elif provider.type == 'anthropic':
            api_key = provider.get_api_key()
            return LLMClient.from_provider(
                'anthropic',
                model=provider.model or 'claude-3-5-sonnet-20241022',
                api_key=api_key,
                base_url=provider.base_url or 'https://api.anthropic.com/v1'
            )
        
        elif provider.type == 'ollama':
            return LLMClient.from_provider(
                'ollama',
                model=provider.model or 'llama3.2',
                base_url=provider.base_url or 'http://localhost:11434'
            )
        
        else:
            raise ValueError(f"Unknown provider type: {provider.type}")
    
    def generate(
        self,
        prompt: str,
        provider_name: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate completion using specified provider.
        
        Args:
            prompt: Input prompt
            provider_name: Provider to use (default if None)
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated text
        """
        client = self.get_client(provider_name)
        
        provider = self.config.get_provider(provider_name)
        if max_tokens is None:
            max_tokens = provider.max_tokens
        
        return client.generate(prompt, max_tokens)
    
    def generate_with_context(
        self,
        question: str,
        context: list,
        provider_name: Optional[str] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate answer with context.
        
        Args:
            question: Question to answer
            context: List of context passages
            provider_name: Provider to use (default if None)
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated answer
        """
        client = self.get_client(provider_name)
        
        provider = self.config.get_provider(provider_name)
        if max_tokens is None:
            max_tokens = provider.max_tokens
        
        return client.generate_with_context(question, context, max_tokens)
    
    def list_available_providers(self) -> list:
        """List all available and configured providers.
        
        Returns:
            List of provider names that are ready to use
        """
        return self.config.list_providers()
    
    def test_provider(self, provider_name: str) -> Dict[str, Any]:
        """Test if provider is working.
        
        Args:
            provider_name: Provider to test
        
        Returns:
            Test results with status and response time
        """
        import time
        
        try:
            start = time.time()
            response = self.generate(
                "Say 'Hello' in one word",
                provider_name=provider_name,
                max_tokens=10
            )
            elapsed = time.time() - start
            
            return {
                'status': 'success',
                'provider': provider_name,
                'response': response,
                'response_time_ms': round(elapsed * 1000, 2)
            }
        
        except Exception as e:
            return {
                'status': 'error',
                'provider': provider_name,
                'error': str(e)
            }
