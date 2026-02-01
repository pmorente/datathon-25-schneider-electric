import shap as shap_lib
import numpy as np
import pandas as pd
from model import RandomForest

def global_shap(model_instance):
    """
    Calculate global SHAP values for the RandomForest model.
    Returns SHAP explainer and SHAP values averaged across samples.
    """


    trained_model = model_instance.rf
    
    # Get the preprocessed data and extract features (X)
    preprocessed_data = model_instance.schneider_electric_challenge_preprocessed
    X = preprocessed_data.drop(columns=["target_variable"])
    
    # Get the feature names in the order they were used for training
    # This ensures SHAP values align correctly with feature names
    feature_names_ordered = list(X.columns)
    
    # Use a sample of the data for SHAP calculation (to avoid long computation)
    # You can adjust the sample size as needed
    sample_size = min(len(X), 1)
    X_sample = X.sample(n=sample_size, random_state=10)
    
    # Ensure X_sample has columns in the same order as training data
    X_sample = X_sample[feature_names_ordered]
    
    # Create SHAP TreeExplainer for RandomForest
    explainer = shap_lib.TreeExplainer(trained_model)
    
    # Calculate SHAP values
    shap_values = explainer.shap_values(X_sample)
    
    # Handle the structure: 100 matrices of 15 rows and 2 columns
    # For binary classification, SHAP returns a list: [array(100, 15), array(100, 15)]
    # We need to stack them to get (100, 15, 2)
    if isinstance(shap_values, list):
        # Stack the two class arrays along a new axis to get (100, 15, 2)
        # shap_values[0] is (100, 15) for class 0, shap_values[1] is (100, 15) for class 1
        shap_values_array = np.stack([shap_values[0], shap_values[1]], axis=2)
    else:
        # If it's already a 3D array, use it as is
        shap_values_array = np.array(shap_values)
    
    print(f"SHAP values calculated for {sample_size} samples")
    print(f"SHAP values shape: {shap_values_array.shape}")
    
    # Calculate average across the 100 samples (axis=0)
    # Result: (15, 2) - average SHAP values for each of 15 features for each of 2 classes
    average_shap_values = np.mean(shap_values_array, axis=0)
    
    print(f"Average SHAP values shape: {average_shap_values.shape}")
    print(f"Average SHAP values (15 features x 2 classes):\n{average_shap_values}")
    
    average_per_feature = np.mean(np.abs(average_shap_values), axis=1)
    

    # Create a DataFrame with feature names and their average SHAP values
    # Use the ordered feature names to ensure correct alignment
    feature_importance_df = pd.DataFrame({
        'feature': feature_names_ordered,
        'average_shap_value': average_per_feature
    }).sort_values('average_shap_value', ascending=False)
    
    print("\nAverage SHAP values per feature (mean absolute value across classes):")
    print(feature_importance_df.to_string(index=False))

    
    return explainer, shap_values_array, X_sample, average_shap_values, feature_importance_df


def local_shap(model_instance, instance_index=None, num_instances=5):
    """
    Calculate local SHAP values for individual instances (similar to LIME).
    Provides explanations for specific predictions.
    
    Parameters:
    -----------
    model_instance : RandomForest
        The trained model instance
    instance_index : int or list, optional
        Specific instance(s) to explain. If None, explains random instances
    num_instances : int, default=5
        Number of instances to explain if instance_index is None
    
    Returns:
    --------
    explainer : SHAP TreeExplainer
        The SHAP explainer object
    local_explanations : dict
        Dictionary containing explanations for each instance
    """
    trained_model = model_instance.rf
    
    # Get the preprocessed data and extract features (X)
    preprocessed_data = model_instance.schneider_electric_challenge_preprocessed
    X = preprocessed_data.drop(columns=["target_variable"])
    y = preprocessed_data["target_variable"]
    
    # Create SHAP TreeExplainer for RandomForest
    explainer = shap_lib.TreeExplainer(trained_model)
    
    # Select instances to explain
    if instance_index is None:
        # Select random instances
        sample_size = min(num_instances, len(X))
        selected_indices = X.sample(n=sample_size, random_state=10).index.tolist()
    elif isinstance(instance_index, int):
        selected_indices = [instance_index]
    else:
        selected_indices = instance_index
    
    # Get the selected instances
    X_selected = X.loc[selected_indices]
    
    # Calculate SHAP values for selected instances
    shap_values = explainer.shap_values(X_selected)
    
    # Handle binary classification
    if isinstance(shap_values, list):
        shap_values_class0 = np.array(shap_values[0])
        shap_values_class1 = np.array(shap_values[1])
    else:
        shap_values_class0 = np.array(shap_values)
        shap_values_class1 = None
    
    # Ensure SHAP values are 2D (samples, features)
    if shap_values_class0.ndim == 1:
        shap_values_class0 = shap_values_class0.reshape(1, -1)
    if shap_values_class1 is not None and shap_values_class1.ndim == 1:
        shap_values_class1 = shap_values_class1.reshape(1, -1)
    
    # Get predictions for these instances
    predictions = trained_model.predict(X_selected)
    prediction_proba = trained_model.predict_proba(X_selected)
    
    # Create local explanations dictionary
    local_explanations = {}
    feature_names = list(X_selected.columns)
    
    for idx, (i, row_idx) in enumerate(zip(selected_indices, X_selected.index)):
        # Get SHAP values for this instance and ensure they're 1-dimensional
        shap_vals_0 = np.array(shap_values_class0[idx]).flatten()
        shap_vals_1 = np.array(shap_values_class1[idx]).flatten() if shap_values_class1 is not None else None
        
        explanation = {
            'instance_index': i,
            'actual_label': y.loc[row_idx] if row_idx in y.index else None,
            'predicted_label': predictions[idx],
            'prediction_probability': {
                'class_0': prediction_proba[idx][0] if len(prediction_proba[idx]) > 0 else None,
                'class_1': prediction_proba[idx][1] if len(prediction_proba[idx]) > 1 else None
            },
            'feature_values': X_selected.iloc[idx].to_dict(),
            'shap_values_class_0': dict(zip(feature_names, shap_vals_0)),
            'shap_values_class_1': dict(zip(feature_names, shap_vals_1)) if shap_vals_1 is not None else None,
            'feature_importance': {}
        }
        
        # Calculate feature importance (absolute SHAP values) for this instance
        if shap_values_class1 is not None:
            # Use the class that was predicted
            if predictions[idx] == 1:
                shap_for_prediction = shap_vals_1
            else:
                shap_for_prediction = shap_vals_0
        else:
            shap_for_prediction = shap_vals_0
        
        # Ensure shap_for_prediction is 1D and matches feature_names length
        shap_for_prediction = np.array(shap_for_prediction).flatten()
        
        # Ensure feature_names and shap_for_prediction have the same length
        min_length = min(len(feature_names), len(shap_for_prediction))
        if len(feature_names) != len(shap_for_prediction):
            print(f"Warning: Feature names length ({len(feature_names)}) != SHAP values length ({len(shap_for_prediction)}). Using min length: {min_length}")
            feature_names_trimmed = feature_names[:min_length]
            shap_for_prediction = shap_for_prediction[:min_length]
        else:
            feature_names_trimmed = feature_names
        
        # Create feature importance DataFrame for this instance
        importance_dict = {
            'feature': list(feature_names_trimmed),
            'shap_value': shap_for_prediction.tolist(),
            'abs_shap_value': np.abs(shap_for_prediction).tolist()
        }
        importance_df = pd.DataFrame(importance_dict).sort_values('abs_shap_value', ascending=False)
        explanation['feature_importance'] = importance_df.to_dict('records')
        
        local_explanations[i] = explanation
    
    print(f"\nLocal SHAP explanations calculated for {len(selected_indices)} instance(s)")
    print(f"Selected instance indices: {selected_indices}")
    
    # Print summary for each instance
    for i in selected_indices:
        exp = local_explanations[i]
        print(f"\n--- Instance {i} ---")
        print(f"Predicted: Class {exp['predicted_label']} (Prob: {exp['prediction_probability']['class_1']:.4f})")
        if exp['actual_label'] is not None:
            print(f"Actual: Class {exp['actual_label']}")
        print("\nTop contributing features:")
        top_features = pd.DataFrame(exp['feature_importance']).head(5)
        for _, row in top_features.iterrows():
            print(f"  {row['feature']}: {row['shap_value']:.6f}")
    
    return explainer, local_explanations


def calculate_shap_for_features_dict(model_instance, features_dict):
    """
    Calculate local SHAP values for a dictionary of features.
    
    Parameters:
    -----------
    model_instance : RandomForest
        The trained model instance
    features_dict : dict
        Dictionary with feature names as keys and values as values
        (should match the feature names from the preprocessed dataset)
    
    Returns:
    --------
    dict with:
    - shap_values_class_0: SHAP values for class 0 (list)
    - shap_values_class_1: SHAP values for class 1 (list)
    - feature_names: List of feature names in order
    - prediction: Model prediction (0 or 1)
    - prediction_proba: Prediction probabilities [prob_class_0, prob_class_1]
    """
    # Convert to DataFrame
    features_df = pd.DataFrame([features_dict])
    
    # Ensure columns are in the same order as training data
    preprocessed_data = model_instance.schneider_electric_challenge_preprocessed
    X_train = preprocessed_data.drop(columns=["target_variable"])
    feature_names_ordered = list(X_train.columns)
    
    # Reorder columns to match training data
    features_df = features_df[feature_names_ordered]
    
    # Create SHAP explainer
    trained_model = model_instance.rf
    explainer = shap_lib.TreeExplainer(trained_model)
    
    # Calculate SHAP values
    shap_values = explainer.shap_values(features_df)
    
    # Get prediction
    prediction = trained_model.predict(features_df)[0]
    prediction_proba = trained_model.predict_proba(features_df)[0]
    
    # Handle binary classification SHAP values
    if isinstance(shap_values, list):
        shap_values_class_0 = shap_values[0][0].tolist()
        shap_values_class_1 = shap_values[1][0].tolist()
    else:
        shap_values_class_0 = shap_values[0, :, 0].tolist()
        shap_values_class_1 = shap_values[0, :, 1].tolist()
    
    # Calculate percentage contributions for the predicted class
    # Use absolute values to calculate percentages
    if int(prediction) == 1:
        shap_values_for_percentage = np.abs(np.array(shap_values_class_1))
    else:
        shap_values_for_percentage = np.abs(np.array(shap_values_class_0))
    
    # Calculate total absolute SHAP value
    total_abs_shap = np.sum(shap_values_for_percentage)
    
    # Calculate percentages (avoid division by zero)
    if total_abs_shap > 0:
        percentages = (shap_values_for_percentage / total_abs_shap * 100).tolist()
    else:
        percentages = [0.0] * len(feature_names_ordered)
    
    # Create feature contributions with percentages
    feature_contributions = []
    for i, feature_name in enumerate(feature_names_ordered):
        feature_contributions.append({
            "feature": feature_name,
            "shap_value_class_0": float(shap_values_class_0[i]),
            "shap_value_class_1": float(shap_values_class_1[i]),
            "percentage_contribution": float(percentages[i])
        })
    
    # Sort by absolute contribution (most impactful first)
    feature_contributions.sort(key=lambda x: abs(x["shap_value_class_1"] if int(prediction) == 1 else x["shap_value_class_0"]), reverse=True)
    
    return {
        "shap_values_class_0": shap_values_class_0,
        "shap_values_class_1": shap_values_class_1,
        "feature_names": feature_names_ordered,
        "prediction": int(prediction),
        "prediction_proba": {
            "class_0": float(prediction_proba[0]),
            "class_1": float(prediction_proba[1])
        },
        "feature_contributions": feature_contributions,
        "feature_contributions_percentage": {
            feature_name: float(percentages[i]) 
            for i, feature_name in enumerate(feature_names_ordered)
        }
    }
