"""
Helper script to check which Gemini models are available with your API key.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

def list_available_models():
    """List all available Gemini models"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ ERROR: GOOGLE_API_KEY not found in .env file")
        return
    
    try:
        genai.configure(api_key=api_key)
        
        print("Checking available Gemini models...\n")
        
        # List all models
        models = genai.list_models()
        
        print("Available models that support generateContent:")
        print("-" * 60)
        
        available_models = []
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                available_models.append(model.name)
                print(f"✓ {model.name}")
                if model.display_name:
                    print(f"  Display Name: {model.display_name}")
                print()
        
        if not available_models:
            print("No models found that support generateContent")
        else:
            print(f"\nRecommended model: {available_models[0] if available_models else 'None'}")
            print("\nYou can use any of these model names in your code.")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("\nMake sure your API key is valid and has access to Gemini API.")

if __name__ == "__main__":
    list_available_models()

