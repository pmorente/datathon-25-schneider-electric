# Schneider Electric Challenge - AI-Powered Sales Opportunity Prediction & Analysis

## 📋 Project Description

This project is an **AI-powered sales opportunity prediction and analysis system** built for the Schneider Electric Challenge. It solves the critical business problem of **predicting which sales opportunities will succeed** and **understanding why** through explainable AI techniques.

### The Problem It Solves

Sales teams at Schneider Electric face the challenge of:
- **Uncertainty in sales forecasting**: Not knowing which opportunities will convert
- **Lack of actionable insights**: Understanding what factors drive successful sales
- **Resource allocation**: Knowing where to focus sales efforts for maximum ROI
- **Black-box predictions**: Traditional ML models don't explain their decisions

### The Solution

This system provides:
1. **Accurate predictions** of sales opportunity success using a Random Forest classifier
2. **Explainable AI** through SHAP (SHapley Additive exPlanations) values that show feature importance
3. **Customer segmentation** via K-means clustering to identify distinct opportunity patterns
4. **Natural language interpretation** using Google Gemini AI to translate technical insights into business-friendly explanations
5. **Scenario analysis** to understand the impact of changing key features (e.g., "What happens if we increase customer contracts by 20%?")
6. **RESTful API** for easy integration with frontend applications

---

## 💡 Inspiration

This project was built for the **Schneider Electric Challenge**, a competition focused on leveraging machine learning and AI to solve real-world business problems in industrial sales. The inspiration came from:

- **The need for explainable AI**: Business stakeholders need to understand and trust ML predictions
- **Bridging the gap between data science and business**: Translating technical model outputs into actionable business insights
- **Real-world applicability**: Creating a system that sales teams can actually use to improve their performance
- **Innovation in sales analytics**: Combining traditional ML with modern AI (Gemini) for natural language interpretation

The challenge required building a complete end-to-end solution that not only predicts but also explains, segments, and provides actionable recommendations.

---

## ⚙️ How It Works

### Core Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Model      │  │  SHAP        │  │  Clustering   │     │
│  │  Training    │→ │  Analysis    │  │  &           │     │
│  │  &           │  │              │  │  Segmentation│     │
│  │  Prediction  │  │              │  │              │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│         │                 │                   │             │
│         └─────────────────┼───────────────────┘             │
│                           │                                 │
│                  ┌─────────▼─────────┐                      │
│                  │  Google Gemini AI │                      │
│                  │  Interpretation  │                      │
│                  └─────────┬─────────┘                      │
│                           │                                 │
│                  ┌─────────▼─────────┐                      │
│                  │   REST API        │                      │
│                  │   Endpoints       │                      │
│                  └───────────────────┘                      │
└─────────────────────────────────────────────────────────────┘
```

### Workflow

1. **Data Preprocessing**
   - Loads sales opportunity dataset (`dataset.csv`)
   - Removes outliers using Local Outlier Factor (LOF)
   - Prepares features for model training

2. **Model Training**
   - Trains a Random Forest Classifier (500 estimators)
   - Uses stratified train-test split (80/20)
   - Evaluates using F1-score and classification report

3. **SHAP Analysis**
   - Calculates global SHAP values to understand overall feature importance
   - Calculates local SHAP values for individual predictions
   - Ranks features by their impact on predictions

4. **Customer Segmentation**
   - Applies K-means clustering (3 clusters) to identify opportunity patterns
   - Analyzes each cluster's characteristics (win rate, size, distinctive features)
   - Generates executive summaries using Gemini AI

5. **Natural Language Interpretation**
   - Formats SHAP results and feature descriptions
   - Sends to Google Gemini AI for interpretation
   - Returns business-friendly explanations

6. **Scenario Analysis**
   - Parses natural language queries (e.g., "increase cust_contracts by 20%")
   - Perturbs features in the dataset
   - Compares predictions before/after changes
   - Analyzes impact using Gemini AI

7. **API Endpoints**
   - Exposes all functionality through REST API
   - Supports CORS for frontend integration
   - Returns JSON responses with structured data

### Key Features

#### 1. **Global SHAP Analysis**
- Calculates average SHAP values across all samples
- Identifies most important features for predictions
- Separates positive vs negative impact features

#### 2. **Local SHAP Explanations**
- Explains individual predictions
- Shows which features contributed to a specific prediction
- Calculates percentage contributions per feature

#### 3. **Customer Segmentation**
- Groups opportunities into 3 clusters based on characteristics
- Identifies high-value vs low-value segments
- Provides actionable insights per cluster

#### 4. **Perturbation Analysis**
- Tests "what-if" scenarios by modifying features
- Shows how predictions change with feature modifications
- Calculates improvement/worsening rates

#### 5. **Natural Language Query**
- Accepts questions in plain English
- Uses Gemini AI to parse queries and extract feature changes
- Returns comprehensive impact analysis

---

## 🛠️ Tech Stack

### Languages & Frameworks
- **Python 3.10**: Core programming language
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI

### Machine Learning & Data Science
- **scikit-learn**: 
  - `RandomForestClassifier` for predictions
  - `KMeans` for clustering
  - `LocalOutlierFactor` for outlier detection
  - `StandardScaler` for feature scaling
  - `train_test_split` for data splitting
- **SHAP (SHapley Additive exPlanations)**: Model explainability library
- **pandas**: Data manipulation and analysis
- **numpy**: Numerical computing

### AI & APIs
- **Google Generative AI (Gemini)**: 
  - Natural language interpretation
  - Query parsing
  - Executive summary generation
  - Impact analysis

### Data & Storage
- **CSV**: Dataset storage (`dataset.csv` with ~35,900 rows)
- **JSON**: API responses and configuration

### Development Tools
- **pytest**: Testing framework
- **httpx**: HTTP client for testing
- **python-dotenv**: Environment variable management
- **pydantic**: Data validation for API requests/responses

### Features in Dataset
The model uses 15 features:
- `product_A_sold_in_the_past`, `product_B_sold_in_the_past`
- `product_A_recommended`
- `product_A`, `product_C`, `product_D`
- `cust_hitrate`, `cust_interactions`, `cust_contracts`
- `opp_month`, `opp_old`
- `competitor_Z`, `competitor_X`, `competitor_Y`
- `cust_in_iberia`
- `target_variable` (0 = failure, 1 = success)

---

## 🔧 Implementation Details

### System Design

#### 1. **Model Architecture** (`model.py`)
```python
RandomForest Class:
├── __init__(): Loads data, preprocesses, trains model
├── preprocessing(): Outlier detection using LOF
├── split_and_train(): Model training with evaluation
├── predict_new_instance(): Single/batch predictions
└── perturbed_tuples(): Generate modified datasets for scenario analysis
```

**Key Design Decisions:**
- **Random Forest**: Chosen for its interpretability (via SHAP) and good performance on tabular data
- **500 estimators**: Balance between accuracy and computation time
- **LOF outlier detection**: Removes anomalies that could skew predictions
- **Stratified split**: Maintains class distribution in train/test sets

#### 2. **Explanatory Methods** (`services/explanatory_methods.py`)
```python
Functions:
├── global_shap(): Calculate average SHAP values across dataset
├── local_shap(): Explain individual predictions
└── calculate_shap_for_features_dict(): SHAP for custom feature sets
```

**Key Features:**
- Uses SHAP TreeExplainer (optimized for tree-based models)
- Handles binary classification (returns SHAP for both classes)
- Calculates percentage contributions for easier interpretation
- Samples data for efficiency (configurable sample size)

#### 3. **Business Analysis** (`services/business_analysis.py`)
```python
Functions:
├── analyze_perturbed_predictions(): Compare original vs modified predictions
├── generate_gemini_impact_analysis(): AI-powered impact interpretation
├── analyze_feature_impact(): ROI and business impact calculation
└── compare_multiple_scenarios(): A/B testing different strategies
```

**Key Features:**
- Perturbation analysis: Tests feature changes on 100 random samples
- Tracks improved vs worsened opportunities
- Calculates confidence changes
- Generates comprehensive business reports

#### 4. **Segmentation** (`services/segmentation.py`)
```python
Functions:
├── cluster_opportunities(): K-means clustering with analysis
├── describe_cluster(): Generate cluster descriptions
└── generate_cluster_analysis_with_gemini(): AI executive summaries
```

**Key Features:**
- 3-cluster segmentation (configurable)
- StandardScaler for feature normalization
- Cluster characterization: win rate, size, distinctive features
- Gemini AI generates business-friendly cluster names and insights

#### 5. **API Layer** (`api.py`)
```python
Endpoints:
├── GET /: API information
├── GET /health: Health check
├── POST /interpret: SHAP interpretation via Gemini
├── GET /shap_global: Global SHAP values (positive/negative features)
├── GET /cluster-report: Customer segmentation analysis
├── GET /predict-scenario: Natural language scenario analysis
└── POST /interpret-question: Answer questions about the model
```

**Key Features:**
- RESTful design with proper HTTP methods
- CORS middleware for frontend integration
- Pydantic models for request/response validation
- Error handling with meaningful messages
- Model initialization on startup (singleton pattern)

### Challenges Faced & Solutions

#### Challenge 1: **Model Explainability**
**Problem**: Random Forest is a "black box" - predictions aren't interpretable by business users.

**Solution**: 
- Integrated SHAP library for model-agnostic explainability
- Implemented both global (overall feature importance) and local (per-prediction) explanations
- Created percentage-based contributions for easier understanding

#### Challenge 2: **Translating Technical Insights to Business Language**
**Problem**: SHAP values are technical - business stakeholders need plain English explanations.

**Solution**:
- Integrated Google Gemini AI for natural language interpretation
- Created structured prompts that include feature descriptions and SHAP results
- Generated executive summaries and actionable insights

#### Challenge 3: **Natural Language Query Parsing**
**Problem**: Users want to ask questions like "What happens if I increase contracts by 20%?" in plain English.

**Solution**:
- Used Gemini AI to parse natural language queries
- Extracted feature names and percentage changes from text
- Validated extracted features against available dataset features
- Applied perturbations and analyzed impact

#### Challenge 4: **Handling Multiple Gemini Models**
**Problem**: Different Gemini models have different availability and capabilities.

**Solution**:
- Implemented fallback mechanism: tries free models first, then paid models
- Handles JSON structured output when available, falls back to text parsing
- Comprehensive error handling with detailed logging

#### Challenge 5: **Efficient SHAP Calculation**
**Problem**: SHAP can be computationally expensive on large datasets.

**Solution**:
- Samples data for global SHAP (configurable sample size)
- Uses TreeExplainer (optimized for tree models, faster than KernelExplainer)
- Caches explainer object for reuse

#### Challenge 6: **API Response Structure**
**Problem**: Frontend needs structured, consistent responses.

**Solution**:
- Used Pydantic models for response validation
- Standardized JSON structure across all endpoints
- Included metadata (feature counts, sample sizes) for context

---

## 📸 Screenshots / Demo Video

### API Endpoints Overview

The API provides comprehensive documentation via Swagger UI at `http://127.0.0.1:8000/docs`:

**Key Endpoints:**
1. **`/interpret`**: Get AI-powered interpretation of SHAP values
2. **`/shap_global`**: View feature importance rankings
3. **`/cluster-report`**: Analyze customer segments
4. **`/predict-scenario`**: Test "what-if" scenarios
5. **`/interpret-question`**: Ask questions about the model

### Example API Response

**GET `/shap_global`** returns:
```json
{
  "feature_positivas": [
    {
      "feature": "cust_contracts",
      "description": "Number of contracts signed with the customer",
      "percentage_value_of_effect_on_the_model": 28.5
    }
  ],
  "feature_negativas": [
    {
      "feature": "opp_old",
      "description": "Indicates if the opportunity has been open for a lot of time",
      "percentage_value_of_effect_on_the_model": 15.2
    }
  ]
}
```

**GET `/predict-scenario?query=increase%20cust_contracts%20by%2020%25`** returns:
```json
{
  "query": "increase cust_contracts by 20%",
  "dictionary_perturbed_features": {"cust_contracts": 20},
  "summary": {
    "total_analyzed": 100,
    "total_changed": 45,
    "improved": 30,
    "worsened": 15
  },
  "gemini_analysis": "Comprehensive AI-generated impact analysis..."
}
```

### Demo Workflow

1. **Start the API**: `uvicorn api:app --reload`
2. **Access Swagger UI**: `http://127.0.0.1:8000/docs`
3. **Test endpoints** interactively
4. **View responses** with structured data and AI interpretations

---

## 🏆 Accomplishments

### Technical Achievements

1. **End-to-End ML Pipeline**
   - Complete data preprocessing pipeline with outlier detection
   - Trained and evaluated Random Forest model with F1-score metrics
   - Integrated explainability from day one

2. **Advanced Explainability**
   - Implemented both global and local SHAP explanations
   - Created percentage-based feature contributions
   - Made technical insights accessible to non-technical users

3. **AI-Powered Interpretation**
   - Successfully integrated Google Gemini AI for natural language generation
   - Created structured prompts for consistent, high-quality interpretations
   - Implemented robust error handling and model fallback mechanisms

4. **Natural Language Interface**
   - Built a system that parses natural language queries
   - Extracts feature modifications from plain English
   - Provides comprehensive impact analysis

5. **Production-Ready API**
   - RESTful design with proper HTTP methods
   - Comprehensive error handling
   - CORS support for frontend integration
   - Swagger/OpenAPI documentation
   - Health checks and monitoring endpoints

6. **Customer Segmentation**
   - Implemented K-means clustering with business-focused analysis
   - Generated executive summaries using AI
   - Identified actionable insights per segment

7. **Scenario Analysis**
   - Built perturbation analysis system
   - Tracks prediction changes with detailed metrics
   - Provides ROI and business impact calculations

### Business Value

1. **Actionable Insights**: Transforms raw predictions into business recommendations
2. **Transparency**: Explains every prediction, building trust in the model
3. **Flexibility**: Allows testing of different strategies through scenario analysis
4. **Accessibility**: Natural language interface makes it usable by non-technical users
5. **Scalability**: API design allows integration with existing systems

---

## 📚 Lessons Learned

### Technical Lessons

1. **Explainability is Not Optional**
   - Business stakeholders need to understand and trust ML predictions
   - SHAP values provide a good balance between accuracy and interpretability
   - Percentage-based contributions are more intuitive than raw SHAP values

2. **AI Integration Requires Robust Error Handling**
   - API keys can fail, models can be unavailable
   - Implemented fallback mechanisms for different Gemini models
   - Always validate AI responses before using them

3. **Natural Language Processing is Challenging**
   - Parsing user queries requires careful prompt engineering
   - Validation is crucial - always check extracted features against available data
   - Provide clear error messages when parsing fails

4. **API Design Matters**
   - Consistent response structures improve frontend development
   - Include metadata (counts, sample sizes) for context
   - Use proper HTTP status codes and error messages

5. **Performance vs Accuracy Trade-offs**
   - SHAP can be slow on large datasets - sampling is necessary
   - TreeExplainer is much faster than KernelExplainer for tree models
   - Cache explainers when possible

6. **Data Quality is Critical**
   - Outlier detection significantly improved model performance
   - Feature engineering and preprocessing are as important as model selection

### Business Lessons

1. **Translation Layer is Essential**
   - Technical outputs (SHAP values) need to be translated to business language
   - AI can bridge the gap between data science and business stakeholders
   - Executive summaries are more valuable than raw statistics

2. **User Experience Matters**
   - Natural language queries make the system more accessible
   - Scenario analysis allows users to explore "what-if" questions
   - Visualizations and structured data help understanding

3. **Actionable Insights Over Raw Data**
   - Business users care about "what to do" not just "what the model says"
   - Cluster analysis with actionable insights is more valuable than just segments
   - Impact analysis helps prioritize efforts

4. **Trust Through Transparency**
   - Explaining predictions builds trust in the system
   - Showing feature contributions helps users understand model behavior
   - Scenario analysis validates model logic

---

## 🚀 Future Improvements

### Short-Term Enhancements

1. **Frontend Dashboard**
   - Build a React/Vue.js frontend for interactive visualizations
   - Real-time SHAP value visualization
   - Interactive cluster exploration
   - Scenario builder with drag-and-drop interface

2. **Enhanced Visualizations**
   - SHAP waterfall plots for individual predictions
   - SHAP summary plots for global feature importance
   - Cluster visualization with 2D/3D projections
   - Feature importance heatmaps

3. **Advanced Scenario Analysis**
   - Multi-feature scenario testing
   - Time-series analysis (how predictions change over time)
   - Cost-benefit analysis with ROI calculations
   - A/B testing framework for different strategies

4. **Model Improvements**
   - Hyperparameter tuning (GridSearch/RandomSearch)
   - Feature engineering (interaction terms, polynomial features)
   - Model ensemble (combining multiple models)
   - Cross-validation for more robust evaluation

5. **Performance Optimization**
   - Caching SHAP values for frequently accessed predictions
   - Parallel processing for batch predictions
   - Database integration for faster data access
   - API rate limiting and request queuing

### Medium-Term Enhancements

1. **Real-Time Predictions**
   - Stream processing for new opportunities
   - WebSocket support for live updates
   - Real-time monitoring and alerting

2. **Advanced Segmentation**
   - Hierarchical clustering for multi-level segmentation
   - Dynamic cluster number selection (elbow method, silhouette score)
   - Cluster evolution tracking over time

3. **Enhanced AI Features**
   - Fine-tuned prompts for better interpretations
   - Multi-language support
   - Custom AI models trained on domain-specific data
   - Conversation history for follow-up questions

4. **Integration Capabilities**
   - CRM integration (Salesforce, HubSpot)
   - Database connectors (PostgreSQL, MongoDB)
   - Data pipeline integration (Apache Airflow)
   - BI tool integration (Tableau, Power BI)

5. **Monitoring & Observability**
   - Model performance tracking (drift detection)
   - Prediction accuracy monitoring
   - API usage analytics
   - Error tracking and alerting

### Long-Term Vision

1. **AutoML Integration**
   - Automatic model selection and tuning
   - Automated feature engineering
   - Model retraining pipelines
   - A/B testing framework for models

2. **Advanced Analytics**
   - Causal inference (understanding cause-effect relationships)
   - Counterfactual analysis ("what would have happened if...")
   - Prescriptive analytics (recommending actions)
   - Anomaly detection for unusual opportunities

3. **Collaborative Features**
   - User annotations and feedback on predictions
   - Team collaboration on scenario analysis
   - Knowledge base for common questions
   - Learning from user corrections

4. **Scalability**
   - Microservices architecture
   - Containerization (Docker, Kubernetes)
   - Cloud deployment (AWS, GCP, Azure)
   - Horizontal scaling for high traffic

5. **Security & Compliance**
   - Authentication and authorization (OAuth2, JWT)
   - Data encryption at rest and in transit
   - GDPR compliance features
   - Audit logging for predictions

---

## 👥 Team Information

### Project Structure

This project was developed as part of the **Schneider Electric Challenge**.

### Roles & Contributions

**Primary Developer**: 
- **Role**: Full-stack ML Engineer / Data Scientist
- **Contributions**:
  - Model development and training (Random Forest implementation)
  - SHAP integration for explainability
  - API design and implementation (FastAPI)
  - Google Gemini AI integration
  - Customer segmentation (K-means clustering)
  - Business analysis and scenario testing
  - Documentation and API specifications
  - Testing and error handling

### Technical Skills Demonstrated

- **Machine Learning**: Random Forest, SHAP, Clustering, Feature Engineering
- **Backend Development**: FastAPI, RESTful API design, Async programming
- **AI Integration**: Google Gemini API, Prompt engineering, Natural language processing
- **Data Science**: Pandas, NumPy, scikit-learn, Data preprocessing, Statistical analysis
- **Software Engineering**: Object-oriented design, Error handling, Code organization
- **DevOps**: Environment management, API deployment, Testing

### Credits

- **Schneider Electric**: Challenge sponsor and dataset provider
- **Google**: Gemini AI API for natural language interpretation
- **SHAP Library**: Model explainability framework
- **scikit-learn**: Machine learning algorithms
- **FastAPI**: Modern web framework

---

## 📝 Additional Notes

### Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Environment Variables**:
   Create `.env` file with:
   ```
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```

3. **Run the API**:
   ```bash
   uvicorn api:app --reload
   ```

4. **Access Documentation**:
   - Swagger UI: `http://127.0.0.1:8000/docs`
   - ReDoc: `http://127.0.0.1:8000/redoc`

### Dataset Information

- **Source**: Schneider Electric Challenge dataset
- **Size**: ~35,900 rows
- **Features**: 15 features + target variable
- **Target**: Binary classification (0 = failure, 1 = success)
- **Preprocessing**: Outlier removal using Local Outlier Factor

### Model Performance

- **Algorithm**: Random Forest Classifier
- **Estimators**: 500 trees
- **Evaluation Metric**: F1-score
- **Train/Test Split**: 80/20 with stratification

---

## 📄 License & Usage

This project was developed for the Schneider Electric Challenge. Please refer to the challenge guidelines for usage and distribution terms.

---

**Last Updated**: 2024
**Version**: 1.0
**Status**: Production Ready

