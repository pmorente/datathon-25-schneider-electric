"""
Simple test to see changed variables and changed targets.
"""

from model import RandomForest
import pandas as pd
import numpy as np

def test_business_analysis():
    """Test to see what variables and targets changed"""
    
    print("=" * 80)
    print("TESTING: Changed Variables and Changed Targets")
    print("=" * 80)
    print()
    
    # Initialize model
    print("Initializing model...")
    model = RandomForest()
    print("✓ Model initialized\n")
    
    # Define perturbed features dictionary
    perturbed_features = {
        "cust_contracts": 20,
        "cust_hitrate": 15,
        "product_A_recommended": 10
    }
    print("Perturbed Features Dictionary:")
    for feature, pct in perturbed_features.items():
        print(f"  {feature}: {pct:+d}%")
    print()
    
    # Get perturbed and original tuples
    print("Generating perturbed tuples...")
    perturbed_df, original_df = model.perturbed_tuples(
        dictionary_perturbed_features=perturbed_features,
        n=100,
        random_state=42
    )
    print()
    
    # Get predictions
    print("Getting predictions...")
    original_predictions = model.rf.predict(original_df)
    perturbed_predictions = model.rf.predict(perturbed_df)
    print()
    
    # Find where predictions changed
    changed_indices = np.where(original_predictions != perturbed_predictions)[0]
    
    print("=" * 80)
    print("CHANGED TARGETS (Predictions)")
    print("=" * 80)
    print(f"Total opportunities analyzed: {len(original_df)}")
    print(f"Predictions that changed: {len(changed_indices)}")
    print()
    
    if len(changed_indices) > 0:
        print("Details of changed predictions:")
        print("-" * 80)
        for idx in changed_indices[:20]:  # Show first 20
            orig_pred = original_predictions[idx]
            pert_pred = perturbed_predictions[idx]
            print(f"Opportunity {idx}: {orig_pred} → {pert_pred}")
        if len(changed_indices) > 20:
            print(f"... and {len(changed_indices) - 20} more")
        print()
    else:
        print("No predictions changed.")
        print()
    
    # Show changed variables (features that were perturbed)
    print("=" * 80)
    print("CHANGED VARIABLES (Features)")
    print("=" * 80)
    print()
    
    for feature in perturbed_features.keys():
        if feature in original_df.columns:
            print(f"{feature}:")
            print(f"  Original values (sample): {original_df[feature].head(5).tolist()}")
            print(f"  Perturbed values (sample): {perturbed_df[feature].head(5).tolist()}")
            print(f"  Original mean: {original_df[feature].mean():.4f}")
            print(f"  Perturbed mean: {perturbed_df[feature].mean():.4f}")
            print(f"  Change: {((perturbed_df[feature].mean() - original_df[feature].mean()) / original_df[feature].mean() * 100):+.2f}%")
            print()
    
    # Summary table of changes
    if len(changed_indices) > 0:
        print("=" * 80)
        print("SUMMARY: Changed Opportunities")
        print("=" * 80)
        print()
        
        summary_data = []
        for idx in changed_indices[:10]:  # First 10
            row_data = {
                'Index': idx,
                'Original_Prediction': original_predictions[idx],
                'Perturbed_Prediction': perturbed_predictions[idx]
            }
            # Add changed feature values
            for feature in perturbed_features.keys():
                if feature in original_df.columns:
                    row_data[f'{feature}_orig'] = original_df.iloc[idx][feature]
                    row_data[f'{feature}_pert'] = perturbed_df.iloc[idx][feature]
            summary_data.append(row_data)
        
        summary_df = pd.DataFrame(summary_data)
        print(summary_df.to_string(index=False))
        if len(changed_indices) > 10:
            print(f"\n... and {len(changed_indices) - 10} more changed opportunities")
        print()


if __name__ == "__main__":
    test_business_analysis()

