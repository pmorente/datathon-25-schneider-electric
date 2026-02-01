"""
Test script for Gemini API Key Rotator
Demonstrates how to use the rotator to handle quota limits.
"""

from services.gemini_rotator import GeminiKeyRotator, generate_content_with_rotation
import google.generativeai as genai


def test_rotator_basic():
    """Basic test of the rotator"""
    print("=" * 80)
    print("Testing Gemini Key Rotator - Basic Usage")
    print("=" * 80)
    
    # Initialize rotator (automatically loads from env vars)
    rotator = GeminiKeyRotator()
    
    print(f"\nAvailable keys: {len(rotator.api_keys)}")
    print(f"Current key index: {rotator.current_key_index}")
    print(f"Current key: {rotator.get_current_key()[:20]}...")
    
    # Test generating content
    try:
        def generate_func(api_key: str):
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash')
            return model.generate_content("Say hello in one sentence.")
        
        result = rotator.execute_with_rotation(generate_func)
        print(f"\n✓ Success! Response: {result.text[:100]}")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")


def test_rotator_with_helper():
    """Test using the helper function"""
    print("\n" + "=" * 80)
    print("Testing Gemini Key Rotator - Helper Function")
    print("=" * 80)
    
    try:
        response = generate_content_with_rotation(
            prompt="What is 2+2? Answer in one word.",
            model_name="gemini-2.0-flash"
        )
        print(f"\n✓ Success! Response: {response.text}")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")


def test_rotator_quota_simulation():
    """Simulate quota error and rotation"""
    print("\n" + "=" * 80)
    print("Testing Gemini Key Rotator - Quota Simulation")
    print("=" * 80)
    
    rotator = GeminiKeyRotator()
    
    # Simulate a function that fails with quota error on first key
    call_count = [0]
    
    def simulate_quota_error(api_key: str):
        call_count[0] += 1
        if call_count[0] == 1:
            # Simulate quota error
            raise Exception("429 Quota exceeded for API key")
        # Success on second try
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')
        return model.generate_content("Say hello.")
    
    try:
        result = rotator.execute_with_rotation(simulate_quota_error)
        print(f"\n✓ Success after rotation! Response: {result.text[:100]}")
        print(f"Total attempts: {call_count[0]}")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")


if __name__ == "__main__":
    print("\n🔑 Gemini API Key Rotator Test\n")
    
    # Test 1: Basic usage
    test_rotator_basic()
    
    # Test 2: Helper function
    test_rotator_with_helper()
    
    # Test 3: Quota simulation (only if you have multiple keys)
    # Uncomment to test:
    # test_rotator_quota_simulation()
    
    print("\n" + "=" * 80)
    print("Tests completed!")
    print("=" * 80)

