import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, classification_report
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import LocalOutlierFactor

class RandomForest():
    def __init__(self):
        self.schneider_electric_challenge = pd.read_csv('dataset.csv')

        # 2. Preprocesamiento de datos
        self.schneider_electric_challenge_preprocessed = self.preprocessing(self.schneider_electric_challenge)

        # 3. Split y entrenamiento del modelo
        self.rf = self.split_and_train(X=self.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"]),
                             y=self.schneider_electric_challenge_preprocessed["target_variable"])

    def entrenar_y_evaluar(self, modelo, X_train, X_test, y_train, y_test, nombre="Modelo"):
        modelo.fit(X_train, y_train)
        y_pred = modelo.predict(X_test)

        print(f"=== {nombre} ===")
        print("F1-score:", f1_score(y_test, y_pred))
        print("\n", classification_report(y_test, y_pred))

        return modelo, f1_score(y_test, y_pred)


    def preprocessing(self, df) -> pd.DataFrame:
        if "id" in df.columns:
            df = df.drop(columns=["id"])

        num_cols = df.select_dtypes(include=['int64', 'float64']).columns
        df_num = df[num_cols]

        # 1. Limpieza de datos (Outlier Detection) -> IMPORTANTE VER EL VALOR DE N_NEIGHBORS ÓPTIMO
        lof = LocalOutlierFactor(n_neighbors=5, contamination="auto")
        y_pred = lof.fit_predict(df_num)

        df_clean_lof = df[y_pred == 1]  # 1 = normal, -1 = outlier

        print("Tamaño original:", df.shape)
        print("Tamaño limpio (LOF):", df_clean_lof.shape)

        return df_clean_lof



    def split_and_train(self, X, y) -> RandomForestClassifier:
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=10)

        rf = RandomForestClassifier(n_estimators=500, random_state=10, n_jobs=-1)

        rf, f1_rf = self.entrenar_y_evaluar(rf, X_train, X_test, y_train, y_test, "RandomForest Optimizado")

        return rf
    
    def predict_new_instance(self, new_data):
        """
        Predict on new instance(s) without retraining the model.
        
        Parameters:
        -----------
        new_data : dict, list of dicts, pandas Series, or pandas DataFrame
            New data to predict on. Can be:
            - A single dict: {'feature1': value1, 'feature2': value2, ...}
            - A list of dicts: [{'feature1': val1, ...}, {'feature1': val2, ...}]
            - A pandas Series (single row)
            - A pandas DataFrame (multiple rows)
        
        Returns:
        --------
        predictions : array
            Predicted class labels
        probabilities : array
            Prediction probabilities for each class
        """
        # Get feature names in the order used for training
        X_train = self.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        feature_names_ordered = list(X_train.columns)
        
        # Convert input to DataFrame
        if isinstance(new_data, dict):
            # Single instance as dict
            new_df = pd.DataFrame([new_data])
        elif isinstance(new_data, list):
            # List of dicts
            new_df = pd.DataFrame(new_data)
        elif isinstance(new_data, pd.Series):
            # Single Series
            new_df = pd.DataFrame([new_data])
        elif isinstance(new_data, pd.DataFrame):
            # Already a DataFrame
            new_df = new_data.copy()
        else:
            raise ValueError("new_data must be a dict, list of dicts, pandas Series, or pandas DataFrame")
        
        # Ensure columns are in the same order as training data
        # Add missing columns with NaN (will be handled by model)
        for col in feature_names_ordered:
            if col not in new_df.columns:
                new_df[col] = np.nan
        
        # Reorder columns to match training data
        new_df = new_df[feature_names_ordered]
        
        # Make predictions
        predictions = self.rf.predict(new_df)
        probabilities = self.rf.predict_proba(new_df)
        
        # Return results in a readable format
        if len(new_df) == 1:
            # Single instance
            return {
                'prediction': predictions[0],
                'probability_class_0': probabilities[0][0],
                'probability_class_1': probabilities[0][1] if len(probabilities[0]) > 1 else None,
                'probabilities': probabilities[0]
            }
        else:
            # Multiple instances
            results = []
            for i in range(len(new_df)):
                results.append({
                    'instance': i,
                    'prediction': predictions[i],
                    'probability_class_0': probabilities[i][0],
                    'probability_class_1': probabilities[i][1] if len(probabilities[i]) > 1 else None,
                    'probabilities': probabilities[i]
                })
            return results
    
    def perturbed_tuples(self, dictionary_perturbed_features, n=100, random_state=42):
        """
        Generate n perturbed tuples from the existing dataset by modifying specified features.
        
        Parameters:
        -----------
        dictionary_perturbed_features : dict
            Dictionary with feature names as keys and percentage changes as values.
            Example: {"cust_hitrate": 40, "cust_contracts": -20}
            - Positive values increase the feature by that percentage
            - Negative values decrease the feature by that percentage
        n : int, default=10
            Number of tuples to grab from the dataset
        random_state : int, default=42
            Random seed for reproducibility
        
        Returns:
        --------
        perturbed_df : pandas DataFrame
            DataFrame containing n perturbed tuples
        original_df : pandas DataFrame
            DataFrame containing the original n tuples (for comparison)
        """
        # Get the preprocessed data without target variable
        X = self.schneider_electric_challenge_preprocessed.drop(columns=["target_variable"])
        
        # Validate that all features in dictionary exist in the dataset
        available_features = list(X.columns)
        for feature in dictionary_perturbed_features.keys():
            if feature not in available_features:
                raise ValueError(f"Feature '{feature}' not found in dataset. Available features: {available_features}")
        
        # Sample n tuples from the dataset
        original_df = X.sample(n=min(n, len(X)), random_state=random_state).copy()
        
        # Create perturbed copy
        perturbed_df = original_df.copy()
        
        # Apply perturbations to specified features
        for feature, percentage in dictionary_perturbed_features.items():
            if feature in perturbed_df.columns:
                # Calculate the change: percentage/100 * original_value
                # Positive percentage increases, negative decreases
                change_factor = 1 + (percentage / 100.0)
                perturbed_df[feature] = perturbed_df[feature] * change_factor
        
        print(f"Generated {len(perturbed_df)} perturbed tuples")
        print(f"Perturbed features: {list(dictionary_perturbed_features.keys())}")
        print(f"Perturbation percentages: {dictionary_perturbed_features}")
        
        return perturbed_df, original_df



