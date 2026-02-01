from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, List
import google.generativeai as genai
from model import RandomForest
from services.explanatory_methods import global_shap, calculate_shap_for_features_dict
from services import segmentation
from services.business_analysis import analyze_perturbed_predictions, generate_gemini_impact_analysis
import os
import numpy as np
import json
import re
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="SHAP Interpretation API", description="API for interpreting SHAP values using Google Gemini")

# Add CORS middleware to handle preflight OPTIONS requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # In production, replace with specific origins like ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods including OPTIONS
    allow_headers=["*"],
)

# Feature descriptions
FEATURE_DESCRIPTIONS = {
    "product_A_sold_in_the_past": "Historical sales of Product A with the customer concerned.",
    "product_B_sold_in_the_past": "Historical sales of Product B with the customer concerned.",
    "product_A_recommended": "Indicates whether Product A was recommended in the past to the customer concerned.",
    "product_A": "Amount we are trying to sell of product A in this opportunity",
    "product_C": "Amount we are trying to sell of product C in this opportunity",
    "product_D": "Amount we are trying to sell of product D in this opportunity",
    "cust_hitrate": "Customer success rate in previous interactions.",
    "cust_interactions": "Number of interactions with the customer.",
    "cust_contracts": "Number of contracts signed with the customer.",
    "opp_month": "Month when the opportunity was created.",
    "opp_old": "Indicates if the opportunity has been open for a lot of time.",
    "competitor_Z": "Presence of competitor Z in the opportunity.",
    "competitor_X": "Presence of competitor X in the opportunity.",
    "competitor_Y": "Presence of competitor Y in the opportunity.",
    "cust_in_iberia": "Indicates if the customer is in Iberia region."
}

# Default prompt template (modifiable)
DEFAULT_PROMPT_TEMPLATE = """You are an expert data scientist analyzing a Random Forest model for predicting sales opportunities.

FEATURE DESCRIPTIONS:
{feature_descriptions}

SHAP ANALYSIS RESULTS:
{shap_results}

Based on the SHAP values above, provide a comprehensive interpretation:

1. **Feature Importance Analysis**: Explain which features are most important for the model's predictions and why.

2. **Business Insights**: Translate the SHAP values into actionable business insights. What do these values tell us about what drives successful sales opportunities?

3. **Recommendations**: Based on the feature importance, what recommendations would you give to the sales team to improve their success rate?

4. **Risk Factors**: Identify features that might indicate high-risk opportunities (negative SHAP values) and explain why.

Please provide a clear, professional analysis that would be useful for business stakeholders.
"""

class InterpretationRequest(BaseModel):
    custom_prompt: Optional[str] = None
    api_key: Optional[str] = None

class FeatureInfo(BaseModel):
    name: str
    description: str

class ClusterInfo(BaseModel):
    name: str
    description: str

class AddedValues(BaseModel):
    features: Optional[List[FeatureInfo]] = []
    cluster: Optional[List[ClusterInfo]] = []

class InterpretQuestionRequest(BaseModel):
    question: str
    added_values: AddedValues
    api_key: Optional[str] = None

class InterpretationResponse(BaseModel):
    interpretation: str
    shap_summary: Dict
    features_analyzed: List[str]

# Initialize model (will be loaded at startup)
model_instance = None

def get_model():
    """Get the initialized model instance"""
    global model_instance
    if model_instance is None:
        raise RuntimeError("Model not initialized. This should not happen if startup event ran correctly.")
    return model_instance

@app.on_event("startup")
async def startup_event():
    """Initialize the model when the server starts"""
    global model_instance
    print("Initializing RandomForest model...")
    try:
        model_instance = RandomForest()
        print("✓ Model initialized successfully")
    except Exception as e:
        print(f"✗ Error initializing model: {str(e)}")
        raise

def format_shap_results(feature_importance_df, average_shap_values, feature_names_original):
    """Format SHAP results into a readable string"""
    results = []
    results.append("\n=== FEATURE IMPORTANCE RANKING (by average SHAP value) ===\n")
    
    # Display features sorted by importance
    for rank, (idx, row) in enumerate(feature_importance_df.iterrows(), 1):
        feature = row['feature']
        shap_value = row['average_shap_value']
        description = FEATURE_DESCRIPTIONS.get(feature, "No description available")
        results.append(f"{rank}. {feature}")
        results.append(f"   Average SHAP Value: {shap_value:.6f}")
        results.append(f"   Description: {description}\n")
    
    results.append("\n=== DETAILED SHAP VALUES (per class) - In Original Feature Order ===\n")
    # Use original feature order to match average_shap_values indices
    for i, feature in enumerate(feature_names_original):
        class_0_val = average_shap_values[i][0]
        class_1_val = average_shap_values[i][1]
        description = FEATURE_DESCRIPTIONS.get(feature, "No description available")
        results.append(f"{feature}:")
        results.append(f"  Description: {description}")
        results.append(f"  Class 0 SHAP Value: {class_0_val:.6f}")
        results.append(f"  Class 1 SHAP Value: {class_1_val:.6f}\n")
    
    return "\n".join(results)

@app.get("/")
async def root():
    return {
        "message": "SHAP Interpretation API",
        "endpoints": {
            "/interpret": "POST - Get SHAP interpretation using Gemini",
            "/health": "GET - Health check"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/interpret", response_model=InterpretationResponse)
async def interpret_shap(request: InterpretationRequest):
    """
    Generate an interpretation of SHAP values using Google Gemini.
    
    - Calculates global SHAP values from the trained model
    - Uses Google Gemini to interpret the results
    - Returns a comprehensive analysis
    """
    try:
        # Get API key from request, environment variable, or .env file
        api_key = request.api_key or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise HTTPException(
                status_code=400,
                detail="Google API key is required. Provide it in the request body, set GOOGLE_API_KEY environment variable, or add it to .env file."
            )
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        # Try free models first, then paid models
        # Free tier models: flash and flash-lite variants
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
        model = None
        model_used = None
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                model_used = model_name
                break
            except Exception:
                continue
        if model is None:
            raise HTTPException(
                status_code=500,
                detail=f"Could not initialize any Gemini model. Tried: {', '.join(model_names)}"
            )
        
        # Get model instance and calculate SHAP values
        model_inst = get_model()
        explainer, shap_values_array, X_sample, average_shap_values, feature_importance_df = global_shap(model_inst)
        
        # Format feature descriptions
        feature_descriptions_text = "\n".join([
            f"- {feature}: {description}"
            for feature, description in FEATURE_DESCRIPTIONS.items()
        ])
        
        # Format SHAP results
        # Get feature names in original order from the model (to match average_shap_values indices)
        X_train = model_inst.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        feature_names_original = list(X_train.columns)
        shap_results_text = format_shap_results(feature_importance_df, average_shap_values, feature_names_original)
        
        # Use custom prompt or default
        prompt_template = request.custom_prompt or DEFAULT_PROMPT_TEMPLATE
        prompt = prompt_template.format(
            feature_descriptions=feature_descriptions_text,
            shap_results=shap_results_text
        )
        
        # Generate interpretation using Gemini
        response = model.generate_content(prompt)
        interpretation = response.text
        
        # Prepare summary
        shap_summary = {
            "top_features": feature_importance_df.head(5).to_dict('records'),
            "total_features": len(feature_names_original),
            "samples_analyzed": len(X_sample)
        }
        
        return InterpretationResponse(
            interpretation=interpretation,
            shap_summary=shap_summary,
            features_analyzed=feature_names_original
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating interpretation: {str(e)}")

@app.get("/prompt-template")
async def get_prompt_template():
    """Get the current prompt template"""
    return {
        "template": DEFAULT_PROMPT_TEMPLATE,
        "variables": {
            "{feature_descriptions}": "Will be replaced with feature descriptions",
            "{shap_results}": "Will be replaced with formatted SHAP results"
        }
    }

class PromptTemplateUpdate(BaseModel):
    template: str

@app.put("/prompt-template")
async def update_prompt_template(request: PromptTemplateUpdate):
    """Update the prompt template (for this session only)"""
    global DEFAULT_PROMPT_TEMPLATE
    DEFAULT_PROMPT_TEMPLATE = request.template
    return {"message": "Prompt template updated", "template": DEFAULT_PROMPT_TEMPLATE}

@app.get("/shap_global")
async def get_shap_global():
    """
    Get global SHAP values with positive and negative features.
    Returns features ordered by impact with their descriptions and percentage effects.
    """
    try:
        # Get model instance and calculate SHAP values
        model_inst = get_model()
        explainer, shap_values_array, X_sample, average_shap_values, feature_importance_df = global_shap(model_inst)
        
        # Get feature names in original order
        X_train = model_inst.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        feature_names_original = list(X_train.columns)
        
        # Calculate average SHAP values per feature (using absolute mean across classes)
        feature_shap_values = {}
        for i, feature in enumerate(feature_names_original):
            # Use mean absolute SHAP value as the impact measure
            avg_abs_shap = np.mean(np.abs(average_shap_values[i]))
            feature_shap_values[feature] = avg_abs_shap
        
        # Calculate total impact for percentage calculation
        total_impact = sum(feature_shap_values.values())
        
        # Separate positive and negative features
        # For SHAP, we'll use the average SHAP value for class 1 (positive class)
        # Positive features push towards success (class 1), negative push away
        positive_features = []
        negative_features = []
        
        for i, feature in enumerate(feature_names_original):
            # Use class 1 SHAP value to determine direction
            shap_class_1 = average_shap_values[i][1] if average_shap_values.shape[1] > 1 else average_shap_values[i][0]
            avg_abs_shap = feature_shap_values[feature]
            
            # Calculate percentage effect (contribution to total impact)
            percentage_effect = (avg_abs_shap / total_impact * 100) if total_impact > 0 else 0
            
            feature_data = {
                "feature": feature,
                "description": FEATURE_DESCRIPTIONS.get(feature, "No description available"),
                "percentage_value_of_effect_on_the_model": round(percentage_effect, 4)
            }
            
            if shap_class_1 > 0:
                positive_features.append(feature_data)
            else:
                negative_features.append(feature_data)
        
        # Sort positive features by impact (descending - most impactful first)
        positive_features.sort(
            key=lambda x: feature_shap_values[x["feature"]],
            reverse=True
        )
        
        # Sort negative features by absolute impact (descending - most impactful first)
        negative_features.sort(
            key=lambda x: feature_shap_values[x["feature"]],
            reverse=True
        )
        
        return {
            "feature_positivas": positive_features,
            "feature_negativas": negative_features
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating global SHAP: {str(e)}")

@app.get("/cluster-report")
async def get_cluster_report(cluster_id: Optional[int] = None):
    """
    Get the cluster report with merged raw and executive data.
    If cluster_id is provided, also returns all opportunities (tuples) for that cluster.
    """
    import json
    
    try:
        model_inst = get_model()
        cluster_report = segmentation.cluster_opportunities(model_inst)
        
        # Get clustered dataframe if cluster_id is requested
        df_clustered = None
        if cluster_id is not None:
            # Re-cluster to get the dataframe with cluster assignments
            df = model_inst.schneider_electric_challenge_preprocessed.copy()
            X = df.drop(columns=["target_variable"])
            from sklearn.preprocessing import StandardScaler
            from sklearn.cluster import KMeans
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            kmeans = KMeans(n_clusters=3, random_state=10)
            cluster_labels = kmeans.fit_predict(X_scaled)
            df["cluster"] = cluster_labels
            df_clustered = df[df["cluster"] == cluster_id].copy()

        # Llamada a Gemini con el reporte
        executive_data = None
        try:
            executive_json = segmentation.generate_cluster_analysis_with_gemini(cluster_report)
            
            # Validar que no esté vacío
            if not executive_json or not executive_json.strip():
                raise ValueError("La respuesta de Gemini está vacía")
            
            # Con response_mime_type="application/json", Gemini devuelve JSON puro
            # Ya no necesitamos extraer con regex, solo parsear directamente
            executive_data = json.loads(executive_json.strip())
            
        except Exception as gemini_error:
            # Si falla Gemini, continuar con solo los datos raw
            print(f"Error al procesar con Gemini: {gemini_error}")

        # Merge clusters_raw and clusters_executive into a single unified structure
        merged_clusters = []
        for raw_cluster in cluster_report:
            cluster_num = raw_cluster.get("cluster")
            
            # Find matching executive data if available
            executive_cluster = None
            if executive_data:
                # Handle different possible structures from Gemini
                if isinstance(executive_data, list):
                    executive_cluster = next(
                        (ec for ec in executive_data if ec.get("cluster") == cluster_num),
                        None
                    )
                elif isinstance(executive_data, dict):
                    # If it's a dict, it might have a "clusters" key or be keyed by cluster number
                    if "clusters" in executive_data:
                        executive_cluster = next(
                            (ec for ec in executive_data["clusters"] if ec.get("cluster") == cluster_num),
                            None
                        )
                    elif str(cluster_num) in executive_data:
                        executive_cluster = executive_data[str(cluster_num)]
            
            # Start with all fields from raw_cluster
            merged_cluster = raw_cluster.copy()
            
            # Override/add fields from executive_cluster if available
            if executive_cluster:
                # Set name (prefer executive name, fallback to default)
                merged_cluster["name"] = executive_cluster.get("name", f"Cluster {cluster_num}")
                # Set executive_summary
                merged_cluster["executive_summary"] = executive_cluster.get("executive_summary", "")
                # Set actionable_insights
                merged_cluster["actionable_insights"] = executive_cluster.get("actionable_insights", [])
                
                # Add ALL other fields from executive_cluster (don't exclude any)
                for key, value in executive_cluster.items():
                    if key not in ["cluster"]:  # Only exclude cluster number to avoid conflicts
                        merged_cluster[key] = value
            else:
                # If no executive data, set default name
                merged_cluster["name"] = f"Cluster {cluster_num}"
                merged_cluster["executive_summary"] = ""
                merged_cluster["actionable_insights"] = []
            
            merged_clusters.append(merged_cluster)

        response = {
            "clusters": merged_clusters
        }
        
        # If cluster_id is provided, add opportunities for that cluster
        if cluster_id is not None and df_clustered is not None:
            # Convert to list of dictionaries
            opportunities = df_clustered.to_dict('records')
            
            # Find the executive cluster data for this specific cluster
            executive_cluster_data = None
            if executive_data:
                if isinstance(executive_data, list):
                    executive_cluster_data = next(
                        (ec for ec in executive_data if ec.get("cluster") == cluster_id),
                        None
                    )
                elif isinstance(executive_data, dict):
                    if "clusters" in executive_data:
                        executive_cluster_data = next(
                            (ec for ec in executive_data["clusters"] if ec.get("cluster") == cluster_id),
                            None
                        )
                    elif str(cluster_id) in executive_data:
                        executive_cluster_data = executive_data[str(cluster_id)]
            
            # Get the merged cluster data for this specific cluster
            selected_cluster = next(
                (c for c in merged_clusters if c.get("cluster") == cluster_id),
                None
            )
            
            response["cluster_opportunities"] = {
                "cluster_id": cluster_id,
                "total_opportunities": len(opportunities),
                "opportunities": opportunities,
                # Include all cluster metadata (from merged_cluster)
                "cluster_metadata": selected_cluster if selected_cluster else None,
                # Include full executive data if available (all fields from Gemini)
                "executive_data": executive_cluster_data if executive_cluster_data else None
            }
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar cluster report: {str(e)}")


@app.get("/predict-scenario")
async def predict_scenario(query: str, api_key: Optional[str] = None):
    """
    Parse a natural language query about feature changes and analyze the impact.
    
    Example queries:
    - "What happens if I increase cust_contracts by 20 percent and cust_hitrate by 15 percent?"
    - "What would happen if I increase product_A_recommended by 10% and decrease opp_old by 5%?"
    
    Parameters:
    -----------
    query : str
        Natural language query describing feature changes
    api_key : str, optional
        Google API key (uses GOOGLE_API_KEY from env if not provided)
    
    Returns:
    --------
    Dict with:
    - dictionary_perturbed_features: Extracted feature changes
    - changed_tuples: List of tuples that changed predictions
    - summary: Summary statistics
    """
    try:
        # Get API key
        gemini_api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not gemini_api_key:
            raise HTTPException(
                status_code=400,
                detail="Google API key is required. Provide it as query parameter or set GOOGLE_API_KEY in .env file."
            )
        
        # Configure Gemini
        genai.configure(api_key=gemini_api_key)
        
        # Try different model names
        model_names = [
            'gemini-2.0-flash',
            'gemini-2.5-flash',
            'gemini-flash-latest',
            'gemini-2.0-flash-lite',
            'gemini-2.5-flash-lite',
            'gemini-flash-lite-latest',
            'gemini-2.5-pro',
            'gemini-pro-latest'
        ]
        model = None
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                break
            except Exception:
                continue
        
        if model is None:
            raise HTTPException(
                status_code=500,
                detail="Could not initialize any Gemini model"
            )
        
        # Get available features for context
        model_inst = get_model()
        X_train = model_inst.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        available_features = list(X_train.columns)
        
        # Create prompt for Gemini to parse the query
        parse_prompt = f"""You are a parser that extracts feature names and percentage changes from natural language queries.

Available features: {', '.join(available_features)}

User query: "{query}"

Extract all feature names and their percentage changes from the query. Return ONLY a valid JSON object in this exact format:
{{
  "feature_name_1": percentage_value_1,
  "feature_name_2": percentage_value_2
}}

Rules:
- Feature names must match exactly from the available features list (case-sensitive)
- Percentage values should be numbers (positive for increase, negative for decrease)
- If a feature is mentioned with "increase" or "by", use positive percentage
- If a feature is mentioned with "decrease" or "reduce", use negative percentage
- Return ONLY the JSON object, no other text

Example:
Query: "What happens if I increase cust_contracts by 20 percent and cust_hitrate by 15 percent?"
Response: {{"cust_contracts": 20, "cust_hitrate": 15}}

Query: "What would happen if I increase product_A_recommended by 10% and decrease opp_old by 5%?"
Response: {{"product_A_recommended": 10, "opp_old": -5}}

Now parse this query: "{query}"
"""
        
        # Get response from Gemini
        response = model.generate_content(parse_prompt)
        response_text = response.text.strip()
        
        # Clean the response (remove markdown code blocks if present)
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)
        response_text = response_text.strip()
        
        # Parse JSON
        try:
            dictionary_perturbed_features = json.loads(response_text)
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to parse Gemini response as JSON: {str(e)}\nResponse: {response_text}"
            )
        
        # Validate that features exist
        for feature in dictionary_perturbed_features.keys():
            if feature not in available_features:
                raise HTTPException(
                    status_code=400,
                    detail=f"Feature '{feature}' not found in dataset. Available features: {available_features}"
                )
        
        # Analyze perturbed predictions
        analysis_result = analyze_perturbed_predictions(
            model_instance=model_inst,
            dictionary_perturbed_features=dictionary_perturbed_features,
            n=100,
            random_state=42
        )
        
        # Calculate SHAP values for changed tuples
        print(f"[API DEBUG] Calculating SHAP values for {len(analysis_result['changed_tuples'])} changed tuples...")
        changed_tuples_with_shap = []
        for tuple_data in analysis_result['changed_tuples']:
            try:
                # Calculate SHAP for original features
                original_shap = calculate_shap_for_features_dict(
                    model_inst,
                    tuple_data['original_features']
                )
                
                # Calculate SHAP for perturbed features
                perturbed_shap = calculate_shap_for_features_dict(
                    model_inst,
                    tuple_data['perturbed_features']
                )
                
                # Add SHAP values to tuple data
                # Include both local SHAP values and percentages
                tuple_data_with_shap = tuple_data.copy()
                tuple_data_with_shap['original_shap'] = {
                    "shap_values_class_0": original_shap["shap_values_class_0"],
                    "shap_values_class_1": original_shap["shap_values_class_1"],
                    "feature_names": original_shap["feature_names"],
                    "prediction": original_shap["prediction"],
                    "prediction_proba": original_shap["prediction_proba"],
                    "feature_contributions_percentage": original_shap["feature_contributions_percentage"]
                }
                tuple_data_with_shap['perturbed_shap'] = {
                    "shap_values_class_0": perturbed_shap["shap_values_class_0"],
                    "shap_values_class_1": perturbed_shap["shap_values_class_1"],
                    "feature_names": perturbed_shap["feature_names"],
                    "prediction": perturbed_shap["prediction"],
                    "prediction_proba": perturbed_shap["prediction_proba"],
                    "feature_contributions_percentage": perturbed_shap["feature_contributions_percentage"]
                }
                
                changed_tuples_with_shap.append(tuple_data_with_shap)
            except Exception as e:
                print(f"[API DEBUG] Error calculating SHAP for tuple {tuple_data.get('index', 'unknown')}: {str(e)}")
                # Add tuple without SHAP if calculation fails
                tuple_data_with_shap = tuple_data.copy()
                tuple_data_with_shap['original_shap'] = None
                tuple_data_with_shap['perturbed_shap'] = None
                changed_tuples_with_shap.append(tuple_data_with_shap)
        
        print(f"[API DEBUG] SHAP calculation completed for {len(changed_tuples_with_shap)} tuples")
        
        # Generate Gemini analysis of the impact
        print(f"[API DEBUG] Starting Gemini impact analysis generation...")
        print(f"[API DEBUG] Analysis result keys: {list(analysis_result.keys())}")
        print(f"[API DEBUG] Total analyzed: {analysis_result.get('total_analyzed', 'N/A')}")
        print(f"[API DEBUG] Total changed: {analysis_result.get('total_changed', 'N/A')}")
        print(f"[API DEBUG] Modified features: {analysis_result.get('dictionary_perturbed_features', {})}")
        
        try:
            print(f"[API DEBUG] Calling generate_gemini_impact_analysis()...")
            gemini_analysis = generate_gemini_impact_analysis(
                analysis_result=analysis_result,
                feature_descriptions=FEATURE_DESCRIPTIONS,
                gemini_api_key=gemini_api_key
            )
            print(f"[API DEBUG] Function returned successfully")
            print(f"[API DEBUG] Analysis length: {len(gemini_analysis) if gemini_analysis else 0} chars")
            
            # Ensure we have a non-empty string
            if not gemini_analysis or not gemini_analysis.strip():
                print(f"[API DEBUG] WARNING: Gemini returned empty analysis")
                gemini_analysis = "Warning: Gemini returned an empty analysis."
        except Exception as e:
            # If Gemini analysis fails, continue without it but log the error
            import traceback
            error_details = f"Error generating Gemini analysis: {str(e)}\nTraceback: {traceback.format_exc()}"
            gemini_analysis = error_details
            print(f"[API DEBUG] ERROR in generate_gemini_impact_analysis: {error_details}")  # Print to console for debugging
        
        return {
            "query": query,
            "dictionary_perturbed_features": analysis_result['dictionary_perturbed_features'],
            "changed_tuples": changed_tuples_with_shap,
            "summary": {
                "total_analyzed": analysis_result['total_analyzed'],
                "total_changed": analysis_result['total_changed'],
                "improved": analysis_result['improved'],
                "worsened": analysis_result['worsened']
            },
            "gemini_analysis": gemini_analysis
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing scenario: {str(e)}")


@app.post("/interpret-question")
async def interpret_question(request: InterpretQuestionRequest):
    """
    Interpret a user question using SHAP values, features, and cluster information.
    
    Parameters:
    -----------
    request : InterpretQuestionRequest
        Contains:
        - question: User's question in natural language
        - added_values: Additional context with features and clusters
            - features: List of feature objects with name and description
            - cluster: List of cluster objects with name and description
        - api_key: Optional Google API key
    
    Returns:
    --------
    Dict with interpretation from Gemini
    """
    try:
        # Get API key
        gemini_api_key = request.api_key or os.getenv("GOOGLE_API_KEY")
        if not gemini_api_key:
            raise HTTPException(
                status_code=400,
                detail="Google API key is required. Provide it in the request body or set GOOGLE_API_KEY in .env file."
            )
        
        # Configure Gemini
        genai.configure(api_key=gemini_api_key)
        
        # Try different model names
        model_names = [
            'gemini-2.0-flash',
            'gemini-2.5-flash',
            'gemini-flash-latest',
            'gemini-2.0-flash-lite',
            'gemini-2.5-flash-lite',
            'gemini-flash-lite-latest',
            'gemini-2.5-pro',
            'gemini-pro-latest'
        ]
        model = None
        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                break
            except Exception:
                continue
        
        if model is None:
            raise HTTPException(
                status_code=500,
                detail="Could not initialize any Gemini model"
            )
        
        # Get model instance and calculate SHAP values
        model_inst = get_model()
        explainer, shap_values_array, X_sample, average_shap_values, feature_importance_df = global_shap(model_inst)
        
        # Get feature names in original order
        X_train = model_inst.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        feature_names_original = list(X_train.columns)
        
        # Format SHAP results
        feature_descriptions_text = "\n".join([
            f"- {feature}: {description}"
            for feature, description in FEATURE_DESCRIPTIONS.items()
        ])
        
        shap_results_text = format_shap_results(feature_importance_df, average_shap_values, feature_names_original)
        
        # Format added features
        added_features_text = ""
        if request.added_values.features:
            added_features_text = "\n\nADDITIONAL FEATURES PROVIDED BY USER:\n"
            for feat in request.added_values.features:
                added_features_text += f"- {feat.name}: {feat.description}\n"
        
        # Format added clusters
        added_clusters_text = ""
        if request.added_values.cluster:
            added_clusters_text = "\n\nCLUSTER INFORMATION PROVIDED BY USER:\n"
            for cluster in request.added_values.cluster:
                added_clusters_text += f"- {cluster.name}: {cluster.description}\n"
        
        # Create comprehensive prompt with heavy emphasis on answering the question
        interpretation_prompt = f"""You are an expert data scientist and business analyst interpreting a Random Forest model for sales opportunity prediction.

CONTEXT:
The model predicts sales opportunities based on various features. You have access to SHAP (SHapley Additive exPlanations) values which show feature importance.

STANDARD FEATURE DESCRIPTIONS:
{feature_descriptions_text}

SHAP ANALYSIS RESULTS (Feature Importance):
{shap_results_text}
{added_features_text}
{added_clusters_text}

USER QUESTION:
{request.question}

CRITICAL INSTRUCTIONS - ANSWER THE QUESTION OBJECTIVELY:

**PRIMARY GOAL: Objectively interpret the values and answer the user's question using the features and clusters provided.**

1. **DIRECTLY ANSWER THE QUESTION FIRST**:
   - Start your response by directly addressing the user's question
   - Do not provide generic analysis - focus specifically on what the user asked
   - If the question mentions specific features or clusters, prioritize those in your answer
   - Provide objective interpretation, not recommendations

2. **OBJECTIVELY INTERPRET THE VALUES**:
   - **Features**: Individual attributes that directly influence the model (e.g., cust_contracts, product_A_recommended, cust_hitrate)
     - When the question involves features, objectively describe what the SHAP values indicate
     - State the SHAP values and what they mean in terms of feature importance
     - Explain the relationship between added features and the model's behavior
     - Present facts about feature impact, not suggestions
   
   - **Clusters**: Groups or segments of opportunities/customers with similar characteristics
     - When the question involves clusters, objectively describe what the cluster information indicates
     - Explain how different clusters are characterized based on the provided descriptions
     - State what the cluster data shows, not what should be done
     - Present cluster characteristics objectively

3. **INTERPRET SHAP VALUES OBJECTIVELY**:
   - State what the SHAP values show about feature importance
   - Present the numerical values and their meaning objectively
   - If the question asks about feature importance, report the SHAP rankings and values
   - If the question asks about specific features, show their SHAP values and interpret what they indicate
   - Avoid prescriptive language - use descriptive language

4. **FEATURE vs CLUSTER DIFFERENTIATION**:
   - **Features** = Model inputs that predict outcomes (use when discussing what drives predictions)
   - **Clusters** = Customer/opportunity segments (use when discussing who/what types are affected)
   - Clearly distinguish between them in your answer
   - If the question mixes both, address each appropriately with objective interpretation

5. **STRUCTURE YOUR ANSWER**:
   - **Direct Answer**: Start with a clear, direct answer to the question
   - **Objective Interpretation**: Use SHAP values, features, and clusters to objectively interpret what the data shows
   - **Specific Examples**: Reference specific features or clusters mentioned in the question or added_values
   - **Factual Analysis**: Present what the values indicate, not what should be done

6. **PRIORITIZE QUESTION-RELEVANT INFORMATION**:
   - Focus on features/clusters that are most relevant to the question
   - If the question mentions specific features, interpret those in detail
   - If the question mentions clusters, provide objective cluster-specific interpretation
   - Don't just list all features - be selective and relevant

IMPORTANT: 
- Focus on OBJECTIVE INTERPRETATION of the values, not recommendations
- Present what the data shows, not what should be done
- Use descriptive language (e.g., "The SHAP values indicate...", "The data shows...")
- Avoid prescriptive language (e.g., "You should...", "It is recommended...")
- Answer the question by interpreting the values objectively

Now answer this question objectively: {request.question}
"""
        
        # Generate interpretation using Gemini
        response = model.generate_content(interpretation_prompt)
        interpretation = response.text
        
        return {
            "question": request.question,
            "interpretation": interpretation,
            "context_used": {
                "shap_features_analyzed": len(feature_names_original),
                "added_features_count": len(request.added_values.features) if request.added_values.features else 0,
                "added_clusters_count": len(request.added_values.cluster) if request.added_values.cluster else 0,
                "added_features": [{"name": f.name, "description": f.description} for f in request.added_values.features] if request.added_values.features else [],
                "added_clusters": [{"name": c.name, "description": c.description} for c in request.added_values.cluster] if request.added_values.cluster else []
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interpreting question: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)


