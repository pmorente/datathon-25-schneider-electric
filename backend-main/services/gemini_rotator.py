"""
Google Gemini API Key Rotator
Handles multiple API keys and rotates when quota is reached.
"""

import os
import google.generativeai as genai
from typing import Optional, List, Callable, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class GeminiKeyRotator:
    """
    Manages multiple Google Gemini API keys and automatically rotates
    when quota limits are reached.
    """
    
    def __init__(self, api_keys: Optional[List[str]] = None):
        """
        Initialize the rotator with API keys.
        
        Parameters:
        -----------
        api_keys : list of str, optional
            List of API keys. If None, loads from environment variables:
            GOOGLE_API_KEY, GOOGLE_API_KEY_1, GOOGLE_API_KEY_2, etc.
        """
        if api_keys is None:
            api_keys = self._load_keys_from_env()
        
        self.api_keys = [key for key in api_keys if key]  # Filter out None/empty keys
        self.current_key_index = 0
        self.failed_keys = set()  # Track keys that have failed
        
        if not self.api_keys:
            raise ValueError("No valid API keys provided")
        
        print(f"[Gemini Rotator] Initialized with {len(self.api_keys)} API key(s)")
    
    def _load_keys_from_env(self) -> List[str]:
        """Load API keys from environment variables"""
        keys = []
        
        # Try GOOGLE_API_KEY first
        main_key = os.getenv("GOOGLE_API_KEY")
        if main_key:
            keys.append(main_key)
        
        # Try numbered keys (GOOGLE_API_KEY_1, GOOGLE_API_KEY_2, etc.)
        i = 1
        while True:
            key = os.getenv(f"GOOGLE_API_KEY_{i}")
            if key:
                keys.append(key)
                i += 1
            else:
                break
        
        return keys
    
    def get_current_key(self) -> str:
        """Get the currently active API key"""
        return self.api_keys[self.current_key_index]
    
    def rotate_to_next_key(self) -> Optional[str]:
        """
        Rotate to the next available API key.
        
        Returns:
        --------
        str or None: The next API key, or None if all keys are exhausted
        """
        # Mark current key as failed
        self.failed_keys.add(self.current_key_index)
        
        # Try to find next available key
        for i in range(len(self.api_keys)):
            next_index = (self.current_key_index + i + 1) % len(self.api_keys)
            if next_index not in self.failed_keys:
                self.current_key_index = next_index
                print(f"[Gemini Rotator] Rotated to API key {self.current_key_index + 1}/{len(self.api_keys)}")
                return self.api_keys[self.current_key_index]
        
        # All keys exhausted
        print(f"[Gemini Rotator] All API keys have been exhausted")
        return None
    
    def reset_failed_keys(self):
        """Reset the list of failed keys (useful for retrying after some time)"""
        self.failed_keys.clear()
        print(f"[Gemini Rotator] Reset failed keys list")
    
    def _is_quota_error(self, error: Exception) -> bool:
        """
        Check if an error is due to quota/rate limiting.
        
        Parameters:
        -----------
        error : Exception
            The error to check
        
        Returns:
        --------
        bool: True if error is quota-related
        """
        error_str = str(error).lower()
        error_type = type(error).__name__
        
        # Common quota/rate limit indicators
        quota_indicators = [
            "quota",
            "rate limit",
            "429",
            "resource exhausted",
            "quota exceeded",
            "too many requests",
            "permission denied",
            "api key not valid"
        ]
        
        return any(indicator in error_str for indicator in quota_indicators)
    
    def execute_with_rotation(
        self,
        func: Callable[[str], Any],
        max_retries: Optional[int] = None
    ) -> Any:
        """
        Execute a function with automatic key rotation on quota errors.
        
        Parameters:
        -----------
        func : callable
            Function that takes an API key as first argument and returns a result
            Example: lambda api_key: genai.GenerativeModel('gemini-pro').generate_content(...)
        max_retries : int, optional
            Maximum number of retries. If None, tries all available keys.
        
        Returns:
        --------
        Result of the function call
        
        Raises:
        -------
        Exception: If all keys fail or max_retries is reached
        """
        if max_retries is None:
            max_retries = len(self.api_keys)
        
        attempts = 0
        last_error = None
        
        while attempts < max_retries:
            current_key = self.get_current_key()
            attempts += 1
            
            try:
                print(f"[Gemini Rotator] Attempt {attempts}/{max_retries} with key {self.current_key_index + 1}")
                result = func(current_key)
                print(f"[Gemini Rotator] Success with key {self.current_key_index + 1}")
                return result
            
            except Exception as e:
                last_error = e
                error_msg = str(e)
                
                print(f"[Gemini Rotator] Error with key {self.current_key_index + 1}: {error_msg[:100]}")
                
                # Check if it's a quota error
                if self._is_quota_error(e):
                    print(f"[Gemini Rotator] Quota error detected, rotating to next key...")
                    next_key = self.rotate_to_next_key()
                    
                    if next_key is None:
                        raise Exception(f"All API keys exhausted. Last error: {error_msg}")
                    
                    # Continue to next iteration with new key
                    continue
                else:
                    # Not a quota error, re-raise
                    print(f"[Gemini Rotator] Non-quota error, not rotating")
                    raise
        
        # All retries exhausted
        raise Exception(f"Max retries ({max_retries}) reached. Last error: {str(last_error)}")


# Global instance
_rotator = None


def get_rotator() -> GeminiKeyRotator:
    """Get or create the global Gemini key rotator instance"""
    global _rotator
    if _rotator is None:
        _rotator = GeminiKeyRotator()
    return _rotator


def reset_rotator():
    """Reset the global rotator (useful for testing or after time period)"""
    global _rotator
    if _rotator:
        _rotator.reset_failed_keys()


def generate_content_with_rotation(
    prompt: str,
    model_name: str = "gemini-2.0-flash",
    generation_config: Optional[Any] = None
) -> Any:
    """
    Generate content using Gemini with automatic key rotation.
    
    Parameters:
    -----------
    prompt : str
        The prompt to send to Gemini
    model_name : str
        The model name to use
    generation_config : optional
        Generation configuration
    
    Returns:
    --------
    Response from Gemini
    """
    rotator = get_rotator()
    
    def _generate(key: str):
        genai.configure(api_key=key)
        model = genai.GenerativeModel(model_name)
        if generation_config:
            model = genai.GenerativeModel(model_name, generation_config=generation_config)
        return model.generate_content(prompt)
    
    return rotator.execute_with_rotation(_generate)

