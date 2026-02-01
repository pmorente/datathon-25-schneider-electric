import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import os
from api import app

client = TestClient(app)

# Mock Google API key for testing
TEST_API_KEY = "test-api-key-12345"

class TestGeminiInterpretation:
    """Test cases for the Gemini interpretation endpoint"""
    
    @patch('api.get_model')
    @patch('api.genai')
    def test_interpret_endpoint_success(self, mock_genai, mock_get_model):
        """Test successful interpretation request"""
        # Mock the model
        mock_model_instance = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value.columns = [
            'product_A_sold_in_the_past', 'product_B_sold_in_the_past', 'product_A_recommended',
            'product_A', 'product_C', 'product_D', 'cust_hitrate', 'cust_interactions',
            'cust_contracts', 'opp_month', 'opp_old', 'competitor_Z', 'competitor_X',
            'competitor_Y', 'cust_in_iberia'
        ]
        mock_get_model.return_value = mock_model_instance
        
        # Mock global_shap
        import pandas as pd
        import numpy as np
        mock_feature_importance_df = pd.DataFrame({
            'feature': ['cust_contracts', 'product_A_recommended', 'cust_hitrate'],
            'average_shap_value': [0.0075, 0.0042, 0.0026]
        })
        mock_average_shap_values = np.array([
            [0.0075, -0.0075],
            [0.0042, -0.0042],
            [0.0026, -0.0026]
        ])
        mock_X_sample = pd.DataFrame({
            'feature1': [1, 2, 3],
            'feature2': [4, 5, 6]
        })
        
        with patch('api.global_shap') as mock_global_shap:
            mock_global_shap.return_value = (
                MagicMock(),  # explainer
                MagicMock(),  # shap_values_array
                mock_X_sample,  # X_sample
                mock_average_shap_values,  # average_shap_values
                mock_feature_importance_df  # feature_importance_df
            )
            
            # Mock Gemini response
            mock_gemini_response = MagicMock()
            mock_gemini_response.text = """
            Based on the SHAP analysis, I can provide the following insights:
            
            1. **Feature Importance Analysis**: 
            - cust_contracts is the most important feature
            - product_A_recommended is second most important
            
            2. **Business Insights**:
            - Customer contracts history is crucial for predictions
            - Product recommendations have significant impact
            
            3. **Recommendations**:
            - Focus on customers with strong contract history
            - Leverage product recommendations
            
            4. **Risk Factors**:
            - Low contract count indicates higher risk
            """
            
            mock_gemini_model = MagicMock()
            mock_gemini_model.generate_content.return_value = mock_gemini_response
            mock_genai.GenerativeModel.return_value = mock_gemini_model
            
            # Make request
            response = client.post(
                "/interpret",
                json={"api_key": TEST_API_KEY}
            )
            
            # Assertions
            assert response.status_code == 200
            data = response.json()
            
            # Check response structure
            assert "interpretation" in data
            assert "shap_summary" in data
            assert "features_analyzed" in data
            
            # Check interpretation content
            assert len(data["interpretation"]) > 0
            assert "Feature Importance" in data["interpretation"] or "important" in data["interpretation"].lower()
            
            # Check shap_summary structure
            assert "top_features" in data["shap_summary"]
            assert "total_features" in data["shap_summary"]
            assert "samples_analyzed" in data["shap_summary"]
            
            # Check features_analyzed
            assert isinstance(data["features_analyzed"], list)
            assert len(data["features_analyzed"]) > 0
    
    def test_interpret_endpoint_missing_api_key(self):
        """Test interpretation request without API key"""
        # Set environment variable to None
        with patch.dict(os.environ, {}, clear=True):
            response = client.post(
                "/interpret",
                json={}
            )
            
            assert response.status_code == 400
            assert "API key" in response.json()["detail"].lower()
    
    @patch('api.get_model')
    @patch('api.genai')
    def test_interpret_endpoint_custom_prompt(self, mock_genai, mock_get_model):
        """Test interpretation with custom prompt"""
        # Mock the model
        mock_model_instance = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value.columns = [
            'product_A_sold_in_the_past', 'product_B_sold_in_the_past'
        ]
        mock_get_model.return_value = mock_model_instance
        
        # Mock global_shap
        import pandas as pd
        import numpy as np
        mock_feature_importance_df = pd.DataFrame({
            'feature': ['product_A_sold_in_the_past'],
            'average_shap_value': [0.005]
        })
        mock_average_shap_values = np.array([[0.005, -0.005]])
        mock_X_sample = pd.DataFrame({'feature1': [1]})
        
        with patch('api.global_shap') as mock_global_shap:
            mock_global_shap.return_value = (
                MagicMock(), MagicMock(), mock_X_sample,
                mock_average_shap_values, mock_feature_importance_df
            )
            
            # Mock Gemini
            mock_gemini_response = MagicMock()
            mock_gemini_response.text = "Custom interpretation response"
            mock_gemini_model = MagicMock()
            mock_gemini_model.generate_content.return_value = mock_gemini_response
            mock_genai.GenerativeModel.return_value = mock_gemini_model
            
            # Custom prompt
            custom_prompt = "Analyze these SHAP values: {feature_descriptions} {shap_results}"
            
            response = client.post(
                "/interpret",
                json={
                    "api_key": TEST_API_KEY,
                    "custom_prompt": custom_prompt
                }
            )
            
            assert response.status_code == 200
            # Verify custom prompt was used
            call_args = mock_gemini_model.generate_content.call_args[0][0]
            assert "Analyze these SHAP values" in call_args
    
    @patch('api.get_model')
    @patch('api.genai')
    def test_interpret_endpoint_gemini_error(self, mock_genai, mock_get_model):
        """Test handling of Gemini API errors"""
        # Mock the model
        mock_model_instance = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value.columns = [
            'product_A_sold_in_the_past'
        ]
        mock_get_model.return_value = mock_model_instance
        
        # Mock global_shap
        import pandas as pd
        import numpy as np
        mock_feature_importance_df = pd.DataFrame({
            'feature': ['product_A_sold_in_the_past'],
            'average_shap_value': [0.005]
        })
        mock_average_shap_values = np.array([[0.005, -0.005]])
        mock_X_sample = pd.DataFrame({'feature1': [1]})
        
        with patch('api.global_shap') as mock_global_shap:
            mock_global_shap.return_value = (
                MagicMock(), MagicMock(), mock_X_sample,
                mock_average_shap_values, mock_feature_importance_df
            )
            
            # Mock Gemini to raise an error
            mock_genai.GenerativeModel.side_effect = Exception("Gemini API Error")
            
            response = client.post(
                "/interpret",
                json={"api_key": TEST_API_KEY}
            )
            
            assert response.status_code == 500
            assert "Error" in response.json()["detail"]
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
        assert "endpoints" in response.json()
    
    def test_get_prompt_template(self):
        """Test getting prompt template"""
        response = client.get("/prompt-template")
        assert response.status_code == 200
        assert "template" in response.json()
        assert "variables" in response.json()
    
    def test_update_prompt_template(self):
        """Test updating prompt template"""
        new_template = "New template: {feature_descriptions} {shap_results}"
        response = client.put(
            "/prompt-template",
            json={"template": new_template}
        )
        assert response.status_code == 200
        assert "updated" in response.json()["message"].lower()
        assert new_template in response.json()["template"]


class TestGeminiAnswerQuality:
    """Test cases to verify Gemini answer quality and structure"""
    
    @patch('api.get_model')
    @patch('api.genai')
    def test_interpretation_contains_required_sections(self, mock_genai, mock_get_model):
        """Test that Gemini interpretation contains expected sections"""
        # Mock setup
        mock_model_instance = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value.columns = [
            'cust_contracts', 'product_A_recommended'
        ]
        mock_get_model.return_value = mock_model_instance
        
        import pandas as pd
        import numpy as np
        mock_feature_importance_df = pd.DataFrame({
            'feature': ['cust_contracts', 'product_A_recommended'],
            'average_shap_value': [0.0075, 0.0042]
        })
        mock_average_shap_values = np.array([
            [0.0075, -0.0075],
            [0.0042, -0.0042]
        ])
        mock_X_sample = pd.DataFrame({'feature1': [1, 2]})
        
        with patch('api.global_shap') as mock_global_shap:
            mock_global_shap.return_value = (
                MagicMock(), MagicMock(), mock_X_sample,
                mock_average_shap_values, mock_feature_importance_df
            )
            
            # Mock Gemini with comprehensive answer
            mock_gemini_response = MagicMock()
            mock_gemini_response.text = """
            # Feature Importance Analysis
            The most important features are cust_contracts and product_A_recommended.
            
            # Business Insights
            Customer contract history is crucial for sales success.
            
            # Recommendations
            Focus on customers with strong contract history.
            
            # Risk Factors
            Low contract count indicates higher risk.
            """
            
            mock_gemini_model = MagicMock()
            mock_gemini_model.generate_content.return_value = mock_gemini_response
            mock_genai.GenerativeModel.return_value = mock_gemini_model
            
            response = client.post(
                "/interpret",
                json={"api_key": TEST_API_KEY}
            )
            
            assert response.status_code == 200
            interpretation = response.json()["interpretation"]
            
            # Check for key sections (case-insensitive)
            interpretation_lower = interpretation.lower()
            assert any(keyword in interpretation_lower for keyword in [
                "feature", "importance", "business", "insight",
                "recommendation", "risk"
            ])
    
    @patch('api.get_model')
    @patch('api.genai')
    def test_prompt_includes_all_shap_data(self, mock_genai, mock_get_model):
        """Test that the prompt sent to Gemini includes all SHAP data"""
        # Mock setup
        mock_model_instance = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value = MagicMock()
        mock_model_instance.schneider_electric_challenge_preprocessed.drop.return_value.columns = [
            'cust_contracts'
        ]
        mock_get_model.return_value = mock_model_instance
        
        import pandas as pd
        import numpy as np
        mock_feature_importance_df = pd.DataFrame({
            'feature': ['cust_contracts'],
            'average_shap_value': [0.0075]
        })
        mock_average_shap_values = np.array([[0.0075, -0.0075]])
        mock_X_sample = pd.DataFrame({'feature1': [1]})
        
        with patch('api.global_shap') as mock_global_shap:
            mock_global_shap.return_value = (
                MagicMock(), MagicMock(), mock_X_sample,
                mock_average_shap_values, mock_feature_importance_df
            )
            
            mock_gemini_response = MagicMock()
            mock_gemini_response.text = "Test response"
            mock_gemini_model = MagicMock()
            mock_gemini_model.generate_content.return_value = mock_gemini_response
            mock_genai.GenerativeModel.return_value = mock_gemini_model
            
            response = client.post(
                "/interpret",
                json={"api_key": TEST_API_KEY}
            )
            
            assert response.status_code == 200
            
            # Verify the prompt sent to Gemini contains required elements
            call_args = mock_gemini_model.generate_content.call_args[0][0]
            assert "FEATURE DESCRIPTIONS" in call_args
            assert "SHAP ANALYSIS RESULTS" in call_args
            assert "cust_contracts" in call_args
            assert "0.0075" in call_args or "0.007500" in call_args


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

