const API_BASE_URL = 'http://127.0.0.1:8000';

/**
 * Helper function to handle fetch errors
 */
async function handleResponse(response) {
  if (!response.ok) {
    let errorMessage = `HTTP error! status: ${response.status}`;
    try {
      const errorData = await response.json();
      errorMessage = errorData.detail || errorData.message || errorMessage;
    } catch (e) {
      // If response is not JSON, try to get text
      try {
        const text = await response.text();
        if (text) errorMessage = text;
      } catch (e2) {
        // Keep default error message
      }
    }
    throw new Error(errorMessage);
  }
  return response.json();
}

/**
 * Wrapper for fetch that handles network errors (CORS, connection refused, etc.)
 */
async function safeFetch(url, options = {}) {
  try {
    const response = await fetch(url, options);
    return response;
  } catch (error) {
    // Handle network errors (CORS, connection refused, etc.)
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error(`Error de conexión: No se pudo conectar al servidor API en ${url}. Verifica que el servidor esté corriendo y que CORS esté configurado correctamente.`);
      }
      if (error.message.includes('CORS')) {
        throw new Error('Error CORS: El servidor API no permite solicitudes desde este origen. Configura CORS en el backend.');
      }
    }
    throw error;
  }
}

/**
 * API service for SHAP Dashboard
 */
class APIService {
  /**
   * Health check
   */
  async healthCheck() {
    try {
      console.log('Health check: Fetching from', `${API_BASE_URL}/health`);
      const response = await safeFetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await handleResponse(response);
      console.log('Health check: Success', data);
      return data;
    } catch (error) {
      console.error('Health check error:', error);
      throw error;
    }
  }

  /**
   * Get global SHAP values (positive and negative features)
   */
  async getGlobalSHAP() {
    try {
      console.log('getGlobalSHAP: Fetching from', `${API_BASE_URL}/shap_global`);
      const response = await safeFetch(`${API_BASE_URL}/shap_global`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await handleResponse(response);
      console.log('getGlobalSHAP: Success', data);
      return data;
    } catch (error) {
      console.error('getGlobalSHAP error:', error);
      throw error;
    }
  }

  /**
   * Get cluster report
   */
  async getClusterReport() {
    try {
      console.log('getClusterReport: Fetching from', `${API_BASE_URL}/cluster-report`);
      const response = await safeFetch(`${API_BASE_URL}/cluster-report`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await handleResponse(response);
      console.log('getClusterReport: Success', data);
      return data;
    } catch (error) {
      console.error('getClusterReport error:', error);
      throw error;
    }
  }

  /**
   * Interpret SHAP values using Gemini
   */
  async interpretSHAP(customPrompt = null, apiKey = null) {
    try {
      console.log('interpretSHAP: Posting to', `${API_BASE_URL}/interpret`);
      const response = await safeFetch(`${API_BASE_URL}/interpret`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          custom_prompt: customPrompt,
          api_key: apiKey
        })
      });
      const data = await handleResponse(response);
      console.log('interpretSHAP: Success', data);
      return data;
    } catch (error) {
      console.error('interpretSHAP error:', error);
      throw error;
    }
  }

  /**
   * Interpret user question
   */
  async interpretQuestion(question, addedValues = { features: [], cluster: [] }, apiKey = null) {
    try {
      console.log('interpretQuestion: Posting to', `${API_BASE_URL}/interpret-question`);
      console.log('interpretQuestion: Payload', { question, addedValues, hasApiKey: !!apiKey });
      const response = await safeFetch(`${API_BASE_URL}/interpret-question`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: question,
          added_values: addedValues,
          api_key: apiKey
        })
      });
      const data = await handleResponse(response);
      console.log('interpretQuestion: Success', data);
      return data;
    } catch (error) {
      console.error('interpretQuestion error:', error);
      throw error;
    }
  }

  /**
   * Predict scenario from natural language query
   */
  async predictScenario(query, apiKey = null) {
    try {
      const encodedQuery = encodeURIComponent(query);
      const url = `${API_BASE_URL}/predict-scenario?query=${encodedQuery}${apiKey ? `&api_key=${apiKey}` : ''}`;
      console.log('predictScenario: Fetching from', url);
      const response = await safeFetch(url, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await handleResponse(response);
      console.log('predictScenario: Success', data);
      return data;
    } catch (error) {
      console.error('predictScenario error:', error);
      throw error;
    }
  }

  /**
   * Get prompt template
   */
  async getPromptTemplate() {
    try {
      const response = await safeFetch(`${API_BASE_URL}/prompt-template`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      return await handleResponse(response);
    } catch (error) {
      console.error('getPromptTemplate error:', error);
      throw error;
    }
  }

  /**
   * Update prompt template
   */
  async updatePromptTemplate(template) {
    try {
      const response = await safeFetch(`${API_BASE_URL}/prompt-template`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ template })
      });
      return await handleResponse(response);
    } catch (error) {
      console.error('updatePromptTemplate error:', error);
      throw error;
    }
  }
}

export default new APIService();

