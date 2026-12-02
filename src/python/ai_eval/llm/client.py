"""Unified LLM client for multiple providers.

This client abstracts away the differences between different LLM providers
and provides a consistent interface for the evaluation pipeline.
"""

from typing import Protocol, Optional
import os


class LLMProvider(Protocol):
    """Protocol for LLM providers."""
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion from prompt."""
        ...


class LLMClient:
    """Unified client for LLM interactions.
    
    Supports multiple providers through a factory pattern:
    - OpenAI (GPT-4, GPT-3.5-turbo)
    - Anthropic (Claude 3.5 Sonnet, Claude 3 Opus)
    - Ollama (local models)
    
    Example:
        >>> client = LLMClient.from_provider("openai", model="gpt-4")
        >>> response = client.generate("What is 2+2?")
    """
    
    def __init__(self, provider: LLMProvider):
        """Initialize client with a provider.
        
        Args:
            provider: LLM provider instance
        """
        self.provider = provider
    
    @classmethod
    def from_provider(
        cls,
        provider_name: str,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        **kwargs
    ) -> 'LLMClient':
        """Create client from provider name.
        
        Args:
            provider_name: One of "openai", "anthropic", "ollama"
            model: Model name (defaults to provider's default model)
            api_key: API key (or from environment variable)
            **kwargs: Additional provider-specific arguments
            
        Returns:
            LLMClient instance
            
        Raises:
            ValueError: If provider_name is not recognized
        """
        from .providers import OpenAIProvider, AnthropicProvider, OllamaProvider
        
        provider_name = provider_name.lower()
        
        if provider_name == "openai":
            api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OpenAI API key required (set OPENAI_API_KEY)")
            provider = OpenAIProvider(
                api_key=api_key,
                model=model or "gpt-4",
                **kwargs
            )
        elif provider_name == "anthropic":
            api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("Anthropic API key required (set ANTHROPIC_API_KEY)")
            provider = AnthropicProvider(
                api_key=api_key,
                model=model or "claude-3-5-sonnet-20241022",
                **kwargs
            )
        elif provider_name == "ollama":
            provider = OllamaProvider(
                model=model or "llama3.2",
                **kwargs
            )
        else:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        return cls(provider)
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion from prompt.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text completion
        """
        return self.provider.generate(prompt, max_tokens)
    
    def generate_with_context(
        self,
        question: str,
        context: list[str],
        max_tokens: int = 1000
    ) -> str:
        """Generate answer with context.
        
        Args:
            question: Question to answer
            context: List of context passages
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated answer
        """
        context_text = "\n\n".join(context)
        prompt = f"""Context:
{context_text}

Question: {question}

Answer:"""
        
        return self.generate(prompt, max_tokens)
