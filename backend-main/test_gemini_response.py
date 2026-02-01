"""
Simple script to test Gemini response with actual SHAP analysis.
This will instantiate the model and call the API to get Gemini's interpretation.
"""

import os
from dotenv import load_dotenv
from model import RandomForest
from services.explanatory_methods import global_shap
import google.generativeai as genai
from api import (
    FEATURE_DESCRIPTIONS,
    DEFAULT_PROMPT_TEMPLATE,
    format_shap_results
)

# Load environment variables
load_dotenv()

def test_gemini_response():
    """Test Gemini response with actual model and SHAP values"""
    
    print("=" * 80)
    print("Testing Gemini Response with SHAP Analysis")
    print("=" * 80)
    
    # Step 1: Instantiate the model
    print("\n[1/4] Instantiating RandomForest model...")
    model = RandomForest()
    print("✓ Model instantiated and trained")
    
    # Step 2: Calculate SHAP values
    print("\n[2/4] Calculating SHAP values...")
    explainer, shap_values_array, X_sample, average_shap_values, feature_importance_df = global_shap(model)
    print("✓ SHAP values calculated")
    
    # Step 3: Format data for Gemini
    print("\n[3/4] Formatting data for Gemini...")
    
    # Format feature descriptions
    feature_descriptions_text = "\n".join([
        f"- {feature}: {description}"
        for feature, description in FEATURE_DESCRIPTIONS.items()
    ])
    
    # Get feature names in original order
    X_train = model.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
    feature_names_original = list(X_train.columns)
    
    # Format SHAP results
    shap_results_text = format_shap_results(feature_importance_df, average_shap_values, feature_names_original)
    
    # Format the prompt
    prompt = DEFAULT_PROMPT_TEMPLATE.format(
        feature_descriptions=feature_descriptions_text,
        shap_results=shap_results_text
    )
    
    print("✓ Data formatted")
    
    # Step 4: Call Gemini API
    print("\n[4/4] Calling Gemini API...")
    
    # Get API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ ERROR: GOOGLE_API_KEY not found in environment variables or .env file")
        print("Please set GOOGLE_API_KEY in your .env file or as an environment variable")
        return
    
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        # Try free models first (Flash variants are free)
        model_names = [
            'gemini-2.0-flash',           # Free - Latest stable Flash
            'gemini-2.5-flash',           # Free - Latest Flash 2.5
            'gemini-flash-latest',         # Free - Always latest Flash
            'gemini-2.0-flash-lite',       # Free - Lite version
            'gemini-2.5-flash-lite',       # Free - Lite version 2.5
            'gemini-flash-lite-latest',    # Free - Always latest Flash-Lite
            'gemini-2.5-pro',              # Paid - Pro model
            'gemini-pro-latest'            # Paid - Always latest Pro
        ]
        model_gemini = None
        model_used = None
        for model_name in model_names:
            try:
                model_gemini = genai.GenerativeModel(model_name)
                model_used = model_name
                break
            except Exception:
                continue
        
        if model_gemini is None:
            print("❌ ERROR: Could not initialize any Gemini model")
            return
        
        print(f"   Using model: {model_used} {'(FREE)' if 'flash' in model_used.lower() or 'lite' in model_used.lower() else '(PAID)'}")
        
        # Generate interpretation
        print("   Sending request to Gemini...")
        response = model_gemini.generate_content(prompt)
        interpretation = response.text
        
        print("✓ Gemini response received\n")
        
        # Display results
        print("=" * 80)
        print("GEMINI INTERPRETATION")
        print("=" * 80)
        print(interpretation)
        print("=" * 80)
        
        # Display summary
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Top 5 Most Important Features:")
        for idx, row in feature_importance_df.head(5).iterrows():
            print(f"  {idx + 1}. {row['feature']}: {row['average_shap_value']:.6f}")
        print(f"\nTotal features analyzed: {len(feature_names_original)}")
        print(f"Samples analyzed: {len(X_sample)}")
        print("=" * 80)
        
    except Exception as e:
        print(f"❌ ERROR calling Gemini API: {str(e)}")
        print("\nMake sure:")
        print("  1. Your GOOGLE_API_KEY is valid")
        print("  2. You have internet connection")
        print("  3. The Gemini API is accessible")
        raise


if __name__ == "__main__":
    test_gemini_response()

