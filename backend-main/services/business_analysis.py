"""
Business analysis tools for comparing perturbed vs original predictions.
Helps demonstrate ROI and business impact of focusing on specific features.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from model import RandomForest
import google.generativeai as genai


def analyze_feature_impact(
    model_instance: RandomForest,
    dictionary_perturbed_features: Dict[str, float],
    n: int = 100,
    random_state: int = 42
) -> Dict:
    """
    Analyze the business impact of changing specific features.
    Compares predictions on original vs perturbed data to show ROI.
    
    Parameters:
    -----------
    model_instance : RandomForest
        Trained model instance
    dictionary_perturbed_features : dict
        Dictionary with feature names and percentage changes
        Example: {"cust_contracts": 20, "cust_hitrate": -10}
    n : int
        Number of tuples to analyze
    random_state : int
        Random seed for reproducibility
    
    Returns:
    --------
    Dict with business impact analysis
    """
    # Get perturbed and original tuples
    perturbed_df, original_df = model_instance.perturbed_tuples(
        dictionary_perturbed_features, n=n, random_state=random_state
    )
    
    # Get predictions for both
    original_predictions = model_instance.rf.predict(original_df)
    perturbed_predictions = model_instance.rf.predict(perturbed_df)
    
    original_proba = model_instance.rf.predict_proba(original_df)
    perturbed_proba = model_instance.rf.predict_proba(perturbed_df)
    
    # Calculate success rates (assuming class 1 is success)
    original_success_rate = np.mean(original_predictions == 1)
    perturbed_success_rate = np.mean(perturbed_predictions == 1)
    success_rate_change = perturbed_success_rate - original_success_rate
    success_rate_change_pct = (success_rate_change / original_success_rate * 100) if original_success_rate > 0 else 0
    
    # Calculate average confidence/probability changes
    original_avg_confidence = np.mean(original_proba[:, 1]) if original_proba.shape[1] > 1 else 0
    perturbed_avg_confidence = np.mean(perturbed_proba[:, 1]) if perturbed_proba.shape[1] > 1 else 0
    confidence_change = perturbed_avg_confidence - original_avg_confidence
    
    # Count opportunities that changed classification
    changed_opportunities = np.sum(original_predictions != perturbed_predictions)
    improved_opportunities = np.sum((original_predictions == 0) & (perturbed_predictions == 1))
    lost_opportunities = np.sum((original_predictions == 1) & (perturbed_predictions == 0))
    
    # Calculate per-opportunity impact
    opportunities_analyzed = len(original_df)
    
    # Create detailed comparison DataFrame
    comparison_df = pd.DataFrame({
        'original_prediction': original_predictions,
        'perturbed_prediction': perturbed_predictions,
        'original_confidence': original_proba[:, 1] if original_proba.shape[1] > 1 else original_proba[:, 0],
        'perturbed_confidence': perturbed_proba[:, 1] if perturbed_proba.shape[1] > 1 else perturbed_proba[:, 0],
        'prediction_changed': original_predictions != perturbed_predictions,
        'improved': (original_predictions == 0) & (perturbed_predictions == 1),
        'worsened': (original_predictions == 1) & (perturbed_predictions == 0)
    })
    
    # Feature-level impact analysis
    feature_impact = {}
    for feature, percentage_change in dictionary_perturbed_features.items():
        if feature in original_df.columns:
            original_avg = original_df[feature].mean()
            perturbed_avg = perturbed_df[feature].mean()
            actual_change = ((perturbed_avg - original_avg) / original_avg * 100) if original_avg != 0 else 0
            
            # Calculate correlation with prediction changes
            feature_change = perturbed_df[feature] - original_df[feature]
            prediction_change = perturbed_proba[:, 1] - original_proba[:, 1] if perturbed_proba.shape[1] > 1 else perturbed_proba[:, 0] - original_proba[:, 0]
            correlation = np.corrcoef(feature_change, prediction_change)[0, 1] if len(feature_change) > 1 else 0
            
            feature_impact[feature] = {
                'percentage_change_applied': percentage_change,
                'original_average': original_avg,
                'perturbed_average': perturbed_avg,
                'actual_change_percentage': actual_change,
                'correlation_with_prediction': correlation
            }
    
    return {
        'summary': {
            'opportunities_analyzed': opportunities_analyzed,
            'original_success_rate': original_success_rate,
            'perturbed_success_rate': perturbed_success_rate,
            'success_rate_change': success_rate_change,
            'success_rate_change_percentage': success_rate_change_pct,
            'original_avg_confidence': original_avg_confidence,
            'perturbed_avg_confidence': perturbed_avg_confidence,
            'confidence_change': confidence_change,
            'opportunities_improved': int(improved_opportunities),
            'opportunities_lost': int(lost_opportunities),
            'opportunities_changed': int(changed_opportunities),
            'improvement_rate': improved_opportunities / opportunities_analyzed if opportunities_analyzed > 0 else 0
        },
        'feature_impact': feature_impact,
        'comparison_data': comparison_df,
        'perturbed_features': dictionary_perturbed_features
    }


def generate_business_report(analysis_results: Dict, assumptions: Dict = None) -> str:
    """
    Generate a business-friendly report from the analysis results.
    
    Parameters:
    -----------
    analysis_results : Dict
        Results from analyze_feature_impact()
    assumptions : Dict, optional
        Business assumptions like:
        - avg_deal_value: Average value per successful opportunity
        - total_opportunities_per_year: Total opportunities in a year
        - cost_to_improve_feature: Cost to improve each feature by 1%
    
    Returns:
    --------
    str: Formatted business report
    """
    summary = analysis_results['summary']
    feature_impact = analysis_results['feature_impact']
    perturbed_features = analysis_results['perturbed_features']
    
    # Default assumptions
    if assumptions is None:
        assumptions = {
            'avg_deal_value': 50000,  # $50k per deal
            'total_opportunities_per_year': 1000,
            'cost_to_improve_feature': {}  # Per feature costs
        }
    
    report = []
    report.append("=" * 80)
    report.append("BUSINESS IMPACT ANALYSIS: FEATURE FOCUS RECOMMENDATIONS")
    report.append("=" * 80)
    report.append("")
    
    # Executive Summary
    report.append("EXECUTIVE SUMMARY")
    report.append("-" * 80)
    report.append(f"Analysis of {summary['opportunities_analyzed']} opportunities")
    report.append(f"Features Modified: {', '.join(perturbed_features.keys())}")
    report.append("")
    
    # Key Metrics
    report.append("KEY METRICS")
    report.append("-" * 80)
    report.append(f"Original Success Rate: {summary['original_success_rate']:.1%}")
    report.append(f"New Success Rate: {summary['perturbed_success_rate']:.1%}")
    report.append(f"Change: {summary['success_rate_change']:+.1%} ({summary['success_rate_change_percentage']:+.1f}%)")
    report.append("")
    report.append(f"Opportunities Improved: {summary['opportunities_improved']}")
    report.append(f"Opportunities Lost: {summary['opportunities_lost']}")
    report.append(f"Net Change: {summary['opportunities_improved'] - summary['opportunities_lost']:+d}")
    report.append("")
    
    # Business Impact (if assumptions provided)
    if assumptions.get('avg_deal_value') and assumptions.get('total_opportunities_per_year'):
        annual_opportunities = assumptions['total_opportunities_per_year']
        avg_deal_value = assumptions['avg_deal_value']
        
        # Calculate annual impact
        original_annual_successes = annual_opportunities * summary['original_success_rate']
        new_annual_successes = annual_opportunities * summary['perturbed_success_rate']
        additional_successes = new_annual_successes - original_annual_successes
        additional_revenue = additional_successes * avg_deal_value
        
        report.append("PROJECTED ANNUAL BUSINESS IMPACT")
        report.append("-" * 80)
        report.append(f"Current Annual Successes: {original_annual_successes:.0f}")
        report.append(f"Projected Annual Successes: {new_annual_successes:.0f}")
        report.append(f"Additional Successes: {additional_successes:+.0f}")
        report.append(f"Additional Revenue: ${additional_revenue:,.0f}")
        report.append("")
    
    # Feature-Level Analysis
    report.append("FEATURE-LEVEL IMPACT ANALYSIS")
    report.append("-" * 80)
    for feature, impact in feature_impact.items():
        report.append(f"\n{feature.upper()}")
        report.append(f"  Change Applied: {impact['percentage_change_applied']:+.1f}%")
        report.append(f"  Original Average: {impact['original_average']:.2f}")
        report.append(f"  New Average: {impact['perturbed_average']:.2f}")
        report.append(f"  Impact on Predictions: {impact['correlation_with_prediction']:+.3f} correlation")
        
        # Calculate ROI if cost data available
        if assumptions.get('cost_to_improve_feature') and feature in assumptions['cost_to_improve_feature']:
            cost_per_percent = assumptions['cost_to_improve_feature'][feature]
            total_cost = cost_per_percent * abs(impact['percentage_change_applied'])
            if additional_revenue > 0:
                roi = (additional_revenue / total_cost - 1) * 100 if total_cost > 0 else float('inf')
                report.append(f"  Estimated Cost: ${total_cost:,.0f}")
                report.append(f"  ROI: {roi:.1f}%")
        report.append("")
    
    # Recommendations
    report.append("RECOMMENDATIONS")
    report.append("-" * 80)
    
    # Sort features by impact
    sorted_features = sorted(
        feature_impact.items(),
        key=lambda x: abs(x[1]['correlation_with_prediction']),
        reverse=True
    )
    
    for feature, impact in sorted_features:
        if impact['correlation_with_prediction'] > 0.1:
            report.append(f"✓ INCREASE focus on {feature}")
            report.append(f"  Strong positive correlation ({impact['correlation_with_prediction']:.3f})")
            report.append(f"  Increasing by {abs(impact['percentage_change_applied'])}% improves success rate")
        elif impact['correlation_with_prediction'] < -0.1:
            report.append(f"⚠ DECREASE focus on {feature}")
            report.append(f"  Negative correlation ({impact['correlation_with_prediction']:.3f})")
            report.append(f"  Current levels may be sufficient or over-invested")
        report.append("")
    
    # Action Items
    report.append("ACTION ITEMS")
    report.append("-" * 80)
    if summary['success_rate_change'] > 0:
        report.append("1. Prioritize improving the features identified above")
        report.append("2. Allocate resources based on correlation strength")
        report.append("3. Monitor success rate improvements monthly")
        report.append("4. Calculate actual ROI vs projected ROI")
    else:
        report.append("1. Review feature changes - some may have negative impact")
        report.append("2. Consider different feature combinations")
        report.append("3. Analyze which specific opportunities improved/worsened")
    
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)


def compare_multiple_scenarios(
    model_instance: RandomForest,
    scenarios: List[Dict[str, float]],
    n: int = 100,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Compare multiple feature change scenarios side-by-side.
    Useful for A/B testing different strategies.
    
    Parameters:
    -----------
    model_instance : RandomForest
        Trained model instance
    scenarios : List[Dict]
        List of scenarios, each with feature changes
        Example: [
            {"cust_contracts": 20},
            {"cust_contracts": 20, "cust_hitrate": 10},
            {"product_A_recommended": 15}
        ]
    n : int
        Number of tuples to analyze per scenario
    random_state : int
        Random seed (use same for all scenarios for fair comparison)
    
    Returns:
    --------
    pd.DataFrame: Comparison of all scenarios
    """
    results = []
    
    for i, scenario in enumerate(scenarios):
        analysis = analyze_feature_impact(
            model_instance, scenario, n=n, random_state=random_state
        )
        
        results.append({
            'scenario': f"Scenario {i+1}",
            'features_changed': ', '.join(scenario.keys()),
            'changes': str(scenario),
            'original_success_rate': analysis['summary']['original_success_rate'],
            'new_success_rate': analysis['summary']['perturbed_success_rate'],
            'success_rate_change': analysis['summary']['success_rate_change'],
            'success_rate_change_pct': analysis['summary']['success_rate_change_percentage'],
            'opportunities_improved': analysis['summary']['opportunities_improved'],
            'opportunities_lost': analysis['summary']['opportunities_lost'],
            'net_change': analysis['summary']['opportunities_improved'] - analysis['summary']['opportunities_lost']
        })
    
    return pd.DataFrame(results)


def calculate_roi_by_feature(
    model_instance: RandomForest,
    feature: str,
    percentage_changes: List[float],
    assumptions: Dict,
    n: int = 100
) -> pd.DataFrame:
    """
    Calculate ROI for different levels of investment in a single feature.
    Shows diminishing returns and optimal investment level.
    
    Parameters:
    -----------
    model_instance : RandomForest
        Trained model instance
    feature : str
        Feature to analyze
    percentage_changes : List[float]
        List of percentage changes to test (e.g., [5, 10, 15, 20, 25])
    assumptions : Dict
        Must include:
        - avg_deal_value: Value per successful deal
        - total_opportunities_per_year: Annual opportunities
        - cost_per_percent: Cost to improve feature by 1%
    n : int
        Number of tuples to analyze
    
    Returns:
    --------
    pd.DataFrame: ROI analysis for each investment level
    """
    results = []
    
    for pct_change in percentage_changes:
        scenario = {feature: pct_change}
        analysis = analyze_feature_impact(model_instance, scenario, n=n)
        
        annual_opportunities = assumptions['total_opportunities_per_year']
        avg_deal_value = assumptions['avg_deal_value']
        cost_per_percent = assumptions['cost_per_percent']
        
        original_successes = annual_opportunities * analysis['summary']['original_success_rate']
        new_successes = annual_opportunities * analysis['summary']['perturbed_success_rate']
        additional_successes = new_successes - original_successes
        additional_revenue = additional_successes * avg_deal_value
        
        total_cost = cost_per_percent * abs(pct_change)
        net_profit = additional_revenue - total_cost
        roi = (additional_revenue / total_cost - 1) * 100 if total_cost > 0 else 0
        
        results.append({
            'investment_percentage': pct_change,
            'investment_cost': total_cost,
            'additional_revenue': additional_revenue,
            'net_profit': net_profit,
            'roi_percentage': roi,
            'additional_successes': additional_successes,
            'success_rate_change': analysis['summary']['success_rate_change']
        })
    
    return pd.DataFrame(results)


def analyze_perturbed_predictions(
    model_instance: RandomForest,
    dictionary_perturbed_features: Dict[str, float],
    n: int = 100,
    random_state: int = 42
) -> Dict:
    """
    Analyze predictions on perturbed vs original data and return changed tuples.
    
    Parameters:
    -----------
    model_instance : RandomForest
        Trained model instance
    dictionary_perturbed_features : dict
        Dictionary with feature names and percentage changes
        Example: {"cust_contracts": 20, "cust_hitrate": -10}
    n : int
        Number of tuples to analyze
    random_state : int
        Random seed for reproducibility
    
    Returns:
    --------
    Dict containing:
    - dictionary_perturbed_features: The input dictionary
    - changed_tuples: List of tuples that changed predictions with their details
    """
    # Get perturbed and original tuples
    perturbed_df, original_df = model_instance.perturbed_tuples(
        dictionary_perturbed_features, n=n, random_state=random_state
    )
    
    # Get predictions for both
    original_predictions = model_instance.rf.predict(original_df)
    perturbed_predictions = model_instance.rf.predict(perturbed_df)
    
    original_proba = model_instance.rf.predict_proba(original_df)
    perturbed_proba = model_instance.rf.predict_proba(perturbed_df)
    
    # Find indices where predictions changed
    changed_indices = np.where(original_predictions != perturbed_predictions)[0]
    
    # Build list of changed tuples with details
    changed_tuples = []
    for idx in changed_indices:
        tuple_data = {
            'index': int(idx),
            'original_prediction': int(original_predictions[idx]),
            'perturbed_prediction': int(perturbed_predictions[idx]),
            'original_confidence': float(original_proba[idx][1]) if original_proba.shape[1] > 1 else float(original_proba[idx][0]),
            'perturbed_confidence': float(perturbed_proba[idx][1]) if perturbed_proba.shape[1] > 1 else float(perturbed_proba[idx][0]),
            'original_features': {},
            'perturbed_features': {}
        }
        
        # Add original and perturbed feature values
        for feature in dictionary_perturbed_features.keys():
            if feature in original_df.columns:
                tuple_data['original_features'][feature] = float(original_df.iloc[idx][feature])
                tuple_data['perturbed_features'][feature] = float(perturbed_df.iloc[idx][feature])
        
        # Add all other feature values for context
        for feature in original_df.columns:
            if feature not in dictionary_perturbed_features:
                tuple_data['original_features'][feature] = float(original_df.iloc[idx][feature])
                tuple_data['perturbed_features'][feature] = float(perturbed_df.iloc[idx][feature])
        
        changed_tuples.append(tuple_data)
    
    return {
        'dictionary_perturbed_features': dictionary_perturbed_features,
        'changed_tuples': changed_tuples,
        'total_analyzed': len(original_df),
        'total_changed': len(changed_tuples),
        'improved': int(np.sum((original_predictions == 0) & (perturbed_predictions == 1))),
        'worsened': int(np.sum((original_predictions == 1) & (perturbed_predictions == 0)))
    }


def generate_gemini_impact_analysis(
    analysis_result: Dict,
    feature_descriptions: Dict[str, str],
    gemini_api_key: str
) -> str:
    """
    Use Gemini to analyze how modified variables have affected the model predictions.
    
    Parameters:
    -----------
    analysis_result : Dict
        Results from analyze_perturbed_predictions() containing:
        - dictionary_perturbed_features: Features that were modified
        - changed_tuples: List of tuples that changed predictions
        - total_analyzed: Total number of tuples analyzed
        - total_changed: Number of tuples that changed predictions
        - improved: Number of opportunities that improved (0->1)
        - worsened: Number of opportunities that worsened (1->0)
    feature_descriptions : Dict[str, str]
        Dictionary mapping feature names to their descriptions
    gemini_api_key : str
        Google Gemini API key
    
    Returns:
    --------
    str: Gemini's analysis of how the modified variables affected the model
    """
    import traceback
    
    # Validate API key
    if not gemini_api_key or not gemini_api_key.strip():
        error_msg = "ERROR: Gemini API key is empty or not provided"
        print(f"[DEBUG] {error_msg}")
        raise ValueError(error_msg)
    
    # Configure Gemini
    try:
        genai.configure(api_key=gemini_api_key)
        print(f"[DEBUG] Gemini configured with API key (length: {len(gemini_api_key)})")
    except Exception as e:
        error_msg = f"ERROR: Failed to configure Gemini: {str(e)}"
        print(f"[DEBUG] {error_msg}")
        print(f"[DEBUG] Traceback: {traceback.format_exc()}")
        raise ValueError(error_msg) from e
    
    # Try different model names (prioritize free models)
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
    last_error = None
    for model_name in model_names:
        try:
            print(f"[DEBUG] Trying to initialize model: {model_name}")
            model = genai.GenerativeModel(model_name)
            print(f"[DEBUG] Successfully initialized model: {model_name}")
            break
        except Exception as e:
            last_error = e
            print(f"[DEBUG] Failed to initialize {model_name}: {str(e)}")
            continue
    
    if model is None:
        error_msg = f"ERROR: Could not initialize any Gemini model. Last error: {str(last_error)}"
        print(f"[DEBUG] {error_msg}")
        if last_error:
            print(f"[DEBUG] Last error traceback: {traceback.format_exc()}")
        raise ValueError(error_msg)
    
    # Extract key information from analysis
    modified_features = analysis_result['dictionary_perturbed_features']
    total_analyzed = analysis_result['total_analyzed']
    total_changed = analysis_result['total_changed']
    improved = analysis_result['improved']
    worsened = analysis_result['worsened']
    changed_tuples = analysis_result['changed_tuples']
    
    # Calculate statistics
    change_rate = (total_changed / total_analyzed * 100) if total_analyzed > 0 else 0
    improvement_rate = (improved / total_analyzed * 100) if total_analyzed > 0 else 0
    worsening_rate = (worsened / total_analyzed * 100) if total_analyzed > 0 else 0
    net_change = improved - worsened
    
    # Format feature information
    features_info = []
    for feature, percentage_change in modified_features.items():
        description = feature_descriptions.get(feature, "No description available")
        features_info.append(f"- {feature}: {description} (Modified by {percentage_change:+.1f}%)")
    
    features_text = "\n".join(features_info)
    
    # Analyze sample changed tuples to understand patterns
    sample_analysis = ""
    if changed_tuples:
        # Get a few examples of improved and worsened cases
        improved_examples = [t for t in changed_tuples if t['original_prediction'] == 0 and t['perturbed_prediction'] == 1][:3]
        worsened_examples = [t for t in changed_tuples if t['original_prediction'] == 1 and t['perturbed_prediction'] == 0][:3]
        
        if improved_examples:
            sample_analysis += "\n\nEXAMPLES OF IMPROVED OPPORTUNITIES (0 -> 1):\n"
            for i, ex in enumerate(improved_examples, 1):
                sample_analysis += f"\nExample {i}:\n"
                sample_analysis += f"  Original confidence: {ex['original_confidence']:.3f}\n"
                sample_analysis += f"  New confidence: {ex['perturbed_confidence']:.3f}\n"
                sample_analysis += "  Modified features:\n"
                for feat, pct in modified_features.items():
                    orig_val = ex['original_features'].get(feat, 'N/A')
                    pert_val = ex['perturbed_features'].get(feat, 'N/A')
                    sample_analysis += f"    {feat}: {orig_val:.2f} -> {pert_val:.2f} ({pct:+.1f}%)\n"
        
        if worsened_examples:
            sample_analysis += "\n\nEXAMPLES OF WORSENED OPPORTUNITIES (1 -> 0):\n"
            for i, ex in enumerate(worsened_examples, 1):
                sample_analysis += f"\nExample {i}:\n"
                sample_analysis += f"  Original confidence: {ex['original_confidence']:.3f}\n"
                sample_analysis += f"  New confidence: {ex['perturbed_confidence']:.3f}\n"
                sample_analysis += "  Modified features:\n"
                for feat, pct in modified_features.items():
                    orig_val = ex['original_features'].get(feat, 'N/A')
                    pert_val = ex['perturbed_features'].get(feat, 'N/A')
                    sample_analysis += f"    {feat}: {orig_val:.2f} -> {pert_val:.2f} ({pct:+.1f}%)\n"
    
    # Create comprehensive prompt for Gemini
    prompt = f"""You are an expert data scientist and business analyst analyzing the impact of feature modifications on a Random Forest sales opportunity prediction model.

CONTEXT:
A perturbation analysis was performed where specific features were modified by certain percentages, and the model's predictions were compared before and after the changes.

MODIFIED FEATURES:
{features_text}

ANALYSIS RESULTS:
- Total opportunities analyzed: {total_analyzed}
- Opportunities with changed predictions: {total_changed} ({change_rate:.1f}%)
- Opportunities that improved (prediction changed from 0 to 1): {improved} ({improvement_rate:.1f}%)
- Opportunities that worsened (prediction changed from 1 to 0): {worsened} ({worsening_rate:.1f}%)
- Net change: {net_change:+d} opportunities
{sample_analysis}

TASK:
Analyze how the modifications to these features have affected the model's predictions. Provide an objective interpretation that covers:

1. **Overall Impact Assessment**:
   - What does the change rate ({change_rate:.1f}%) indicate about the sensitivity of the model to these feature modifications?
   - Is the impact significant, moderate, or minimal?

2. **Feature-by-Feature Analysis**:
   - For each modified feature, explain how the percentage change likely affected the model's behavior
   - Which features appear to have the strongest impact based on the results?
   - Are there any unexpected effects from the modifications?

3. **Prediction Changes Analysis**:
   - What patterns do you observe in the improved vs worsened opportunities?
   - What do the confidence score changes indicate about the model's certainty?
   - Are the changes consistent with what you would expect given the feature modifications?

4. **Model Behavior Insights**:
   - What does this analysis reveal about how the model weighs these features?
   - Are there any interactions between the modified features that might explain the results?
   - What does the net change ({net_change:+d}) tell us about the overall effect?

5. **Business Implications**:
   - What do these results suggest about the importance of these features in real-world scenarios?
   - How might these findings inform business strategy?

IMPORTANT:
- Be objective and data-driven in your analysis
- Use descriptive language (e.g., "The data shows...", "The results indicate...")
- Avoid prescriptive recommendations - focus on interpreting what the data reveals
- Reference specific numbers and percentages from the analysis
- Explain the relationships between feature modifications and prediction changes
- Answer directly and concisely without unnecessary introductions or preambles

Provide a comprehensive, professional analysis that would be useful for both technical and business stakeholders. Start your analysis immediately without greetings or introductory phrases.
"""
    
    # Generate analysis using Gemini
    try:
        print(f"[DEBUG] Generating content with Gemini (prompt length: {len(prompt)} chars)")
        response = model.generate_content(prompt)
        print(f"[DEBUG] Gemini response received")
        
        if not response:
            error_msg = "ERROR: Gemini returned None response"
            print(f"[DEBUG] {error_msg}")
            raise ValueError(error_msg)
        
        if not hasattr(response, 'text'):
            error_msg = f"ERROR: Gemini response has no 'text' attribute. Response type: {type(response)}, attributes: {dir(response)}"
            print(f"[DEBUG] {error_msg}")
            raise ValueError(error_msg)
        
        analysis_text = response.text
        if not analysis_text or not analysis_text.strip():
            error_msg = "ERROR: Gemini returned empty text"
            print(f"[DEBUG] {error_msg}")
            print(f"[DEBUG] Response object: {response}")
            raise ValueError(error_msg)
        
        print(f"[DEBUG] Gemini analysis generated successfully (length: {len(analysis_text)} chars)")
        return analysis_text
        
    except Exception as e:
        error_msg = f"ERROR generating Gemini analysis: {str(e)}"
        print(f"[DEBUG] {error_msg}")
        print(f"[DEBUG] Exception type: {type(e).__name__}")
        print(f"[DEBUG] Full traceback:\n{traceback.format_exc()}")
        
        # Try to get more details from the exception
        if hasattr(e, 'message'):
            print(f"[DEBUG] Exception message: {e.message}")
        if hasattr(e, 'args'):
            print(f"[DEBUG] Exception args: {e.args}")
        
        raise ValueError(error_msg) from e

