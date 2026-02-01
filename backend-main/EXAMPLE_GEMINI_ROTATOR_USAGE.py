"""
Example: How to use Gemini Key Rotator in your code

This shows how to replace existing Gemini calls with the rotator
to automatically handle quota limits.
"""

from services.gemini_rotator import GeminiKeyRotator, generate_content_with_rotation
import google.generativeai as genai


# ============================================================================
# EXAMPLE 1: Using the helper function (simplest)
# ============================================================================

def example_simple_usage():
    """Simplest way - use the helper function"""
    try:
        response = generate_content_with_rotation(
            prompt="Your prompt here",
            model_name="gemini-2.0-flash"
        )
        return response.text
    except Exception as e:
        print(f"Error: {e}")
        return None


# ============================================================================
# EXAMPLE 2: Using the rotator directly with custom function
# ============================================================================

def example_custom_function():
    """Use rotator with a custom function"""
    rotator = GeminiKeyRotator()
    
    def my_gemini_call(api_key: str):
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content("Your prompt here")
        return response
    
    try:
        response = rotator.execute_with_rotation(my_gemini_call)
        return response.text
    except Exception as e:
        print(f"Error: {e}")
        return None


# ============================================================================
# EXAMPLE 3: Replace existing code pattern
# ============================================================================

def example_replace_existing_pattern():
    """
    BEFORE (old code):
    ```python
    api_key = os.getenv("GOOGLE_API_KEY")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')
    response = model.generate_content(prompt)
    ```
    
    AFTER (with rotator):
    """
    from services.gemini_rotator import generate_content_with_rotation
    
    try:
        response = generate_content_with_rotation(
            prompt="Your prompt here",
            model_name="gemini-2.0-flash"
        )
        return response.text
    except Exception as e:
        print(f"Error: {e}")
        return None


# ============================================================================
# EXAMPLE 4: With generation config
# ============================================================================

def example_with_generation_config():
    """Using rotator with generation config (for JSON responses, etc.)"""
    from services.gemini_rotator import get_rotator
    
    rotator = get_rotator()
    
    def generate_with_config(api_key: str):
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            'gemini-2.0-flash',
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        return model.generate_content("Your prompt here")
    
    try:
        response = rotator.execute_with_rotation(generate_with_config)
        return response.text
    except Exception as e:
        print(f"Error: {e}")
        return None


# ============================================================================
# EXAMPLE 5: Multiple model fallback with rotator
# ============================================================================

def example_multiple_models():
    """Try multiple models with automatic key rotation"""
    from services.gemini_rotator import get_rotator
    
    rotator = get_rotator()
    model_names = [
        'gemini-2.0-flash',
        'gemini-2.5-flash',
        'gemini-flash-latest',
        'gemini-2.0-flash-lite',
    ]
    
    for model_name in model_names:
        def generate_with_model(api_key: str):
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(model_name)
            return model.generate_content("Your prompt here")
        
        try:
            response = rotator.execute_with_rotation(generate_with_model)
            return response.text
        except Exception as e:
            print(f"Failed with {model_name}: {e}")
            continue
    
    raise Exception("All models and keys failed")


if __name__ == "__main__":
    print("Examples of using Gemini Key Rotator")
    print("=" * 80)
    print("\nSee the functions above for different usage patterns.")
    print("\nTo use in your code:")
    print("1. Import: from services.gemini_rotator import generate_content_with_rotation")
    print("2. Replace genai calls with: generate_content_with_rotation(prompt='...')")
    print("\nThe rotator will automatically:")
    print("- Try GOOGLE_API_KEY first")
    print("- Rotate to GOOGLE_API_KEY_1 if quota exceeded")
    print("- Rotate to GOOGLE_API_KEY_2 if quota exceeded")
    print("- And so on...")

