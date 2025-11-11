"""API key validation service."""
import re
from typing import Optional
import requests
import logging

logger = logging.getLogger(__name__)


class APIKeyValidator:
    """Service for validating API keys."""
    
    @staticmethod
    def validate_openai_key(api_key: str) -> tuple[bool, Optional[str]]:
        """
        Validate OpenAI API key format and test connection.
        
        Args:
            api_key: OpenAI API key to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not api_key or not api_key.strip():
            return False, "API key cannot be empty"
        
        # OpenAI API keys start with "sk-" and are 51 characters long
        if not api_key.startswith("sk-"):
            return False, "Invalid OpenAI API key format (must start with 'sk-')"
        
        if len(api_key) < 20:
            return False, "Invalid OpenAI API key format (too short)"
        
        # Test the key with a simple API call
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            # Use a lightweight endpoint to test the key
            response = requests.get(
                "https://api.openai.com/v1/models",
                headers=headers,
                timeout=5,
            )
            
            if response.status_code == 200:
                return True, None
            elif response.status_code == 401:
                return False, "Invalid OpenAI API key (unauthorized)"
            else:
                return False, f"OpenAI API error: {response.status_code}"
        except requests.exceptions.Timeout:
            return False, "OpenAI API request timed out"
        except requests.exceptions.RequestException as e:
            logger.warning(f"OpenAI API key validation request failed: {e}")
            # If we can't reach the API, we'll still accept the key format
            # The user will find out if it's invalid when they try to use it
            return True, None
    
    @staticmethod
    def validate_tavily_key(api_key: str) -> tuple[bool, Optional[str]]:
        """
        Validate Tavily API key format and test connection.
        
        Args:
            api_key: Tavily API key to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not api_key or not api_key.strip():
            return False, "API key cannot be empty"
        
        # Tavily API keys are typically alphanumeric strings
        # They don't have a specific format, so we'll just check length
        if len(api_key) < 10:
            return False, "Invalid Tavily API key format (too short)"
        
        # Test the key using the Tavily client
        try:
            from tavily import TavilyClient
            
            # Create a client with the API key
            tavily_client = TavilyClient(api_key=api_key)
            
            # Try a simple search to validate the key
            # Use a very simple query with minimal results to reduce API usage
            response = tavily_client.search(
                query="test",
                max_results=1,
            )
            
            # If we get here without an exception, the key is valid
            return True, None
            
        except ImportError:
            logger.warning("Tavily client not available, skipping validation")
            # If the package isn't available, just validate format
            return True, None
        except Exception as e:
            error_msg = str(e).lower()
            error_type = type(e).__name__.lower()
            
            # Check for authentication/authorization errors
            if any(keyword in error_msg for keyword in ["unauthorized", "401", "403", "forbidden", "authentication", "invalid api key", "api key"]):
                logger.warning(f"Tavily API key validation failed: {e}")
                return False, "Invalid Tavily API key (unauthorized)"
            elif "timeout" in error_msg:
                logger.warning(f"Tavily API key validation timed out: {e}")
                # Timeout doesn't necessarily mean the key is invalid
                # Accept it and let the user find out when they use it
                return True, None
            else:
                # For any other error (network issues, API errors, etc.),
                # we'll accept the key format to avoid false negatives
                # The user will find out if it's invalid when they try to use it
                logger.warning(f"Tavily API key validation encountered an error (accepting key): {e} (type: {error_type})")
                return True, None

