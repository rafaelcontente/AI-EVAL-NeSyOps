"""LLM provider implementations.

Each provider implements the LLMProvider protocol and handles
the specifics of each LLM API.
"""

from typing import Optional
import requests


class OpenAIProvider:
    """OpenAI API provider (GPT-4, GPT-3.5-turbo)."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        base_url: str = "https://api.openai.com/v1"
    ):
        """Initialize OpenAI provider.
        
        Args:
            api_key: OpenAI API key
            model: Model name (gpt-4, gpt-3.5-turbo, etc.)
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using OpenAI API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()


class AnthropicProvider:
    """Anthropic API provider (Claude 3.5 Sonnet, Claude 3 Opus)."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022",
        base_url: str = "https://api.anthropic.com/v1"
    ):
        """Initialize Anthropic provider.
        
        Args:
            api_key: Anthropic API key
            model: Model name
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Anthropic API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/messages"
        
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["content"][0]["text"].strip()


class OllamaProvider:
    """Ollama provider for local models."""
    
    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434"
    ):
        """Initialize Ollama provider.
        
        Args:
            model: Model name (llama3.2, mistral, etc.)
            base_url: Ollama server URL
        """
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Ollama API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate (not used by Ollama)
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/api/generate"
        
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(url, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["response"].strip()


class GoogleGeminiProvider:
    """Google Gemini API provider."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "gemini-pro",
        base_url: str = "https://generativelanguage.googleapis.com/v1beta"
    ):
        """Initialize Google Gemini provider.
        
        Args:
            api_key: Google AI API key
            model: Model name (gemini-pro, gemini-pro-vision)
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Gemini API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"
        
        headers = {
            "Content-Type": "application/json"
        }
        
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": 0.7
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["candidates"][0]["content"]["parts"][0]["text"].strip()


class MistralProvider:
    """Mistral AI API provider."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "mistral-large-latest",
        base_url: str = "https://api.mistral.ai/v1"
    ):
        """Initialize Mistral provider.
        
        Args:
            api_key: Mistral API key
            model: Model name (mistral-large-latest, mistral-medium-latest)
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Mistral API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()


class GroqProvider:
    """Groq API provider (ultra-fast inference)."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "mixtral-8x7b-32768",
        base_url: str = "https://api.groq.com/openai/v1"
    ):
        """Initialize Groq provider.
        
        Args:
            api_key: Groq API key
            model: Model name (mixtral-8x7b-32768, llama2-70b-4096)
            base_url: API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
    
    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Groq API.
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()
