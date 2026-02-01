# Deal Intelligence Hub (Schneider Electric Challenge)

An **AI-powered sales opportunity prediction and analysis system** that combines **machine learning**, **explainable AI (SHAP)**, **customer segmentation**, and **natural-language insights (Google Gemini)**. The repository is split into a **FastAPI backend** and a **React dashboard frontend**.

## What this project does

- **Predicts deal success** using a tabular ML model (Random Forest).
- **Explains predictions** with **SHAP** (global drivers + per-opportunity explanations).
- **Segments opportunities** with **K-means clustering** (cluster win-rates, characteristics, executive summaries).
- **Supports “what-if” / counterfactual analysis** by perturbing features and comparing outcomes.
- **Translates technical outputs into business language** using **Google Gemini**.
- **Exposes everything through a REST API** consumed by the dashboard.

## Architecture (high level)

- **Frontend** (`frontend-main/`): React + Vite dashboard for exploring SHAP drivers, clusters, and natural-language queries.
- **Backend** (`backend-main/`): FastAPI service that trains/loads the model, computes SHAP, performs clustering, and calls Gemini for explanations.

## Tech stack

### Frontend
- **React 18**
- **Vite**
- **Tailwind CSS**
- **Lucide React** (icons)

### Backend / ML
- **Python 3.10**
- **FastAPI** + **Uvicorn**
- **scikit-learn** (RandomForestClassifier, KMeans, preprocessing, LOF outlier detection)
- **SHAP** (TreeExplainer)
- **pandas / numpy**
- **Google Generative AI (Gemini)** for:
  - natural-language interpretation of SHAP outputs
  - parsing scenario queries (e.g., “increase cust_contracts by 20%”)
  - executive summaries for clusters and impact analysis

### Testing / tooling
- **pytest**
- **httpx**
- **python-dotenv**
- **pydantic**

## What we learned (and what we used)

- **End-to-end ML delivery**: going from a raw dataset (`backend-main/dataset.csv`) to a model that can be served and consumed by a UI.
- **Explainable AI in practice**: using SHAP for both **global** feature importance and **local** per-sample explanations, and presenting them in a way that’s usable for business users.
- **Scenario / counterfactual thinking**: designing “what-if” workflows and summarizing impact (improved vs worsened predictions, confidence shifts).
- **AI as a translation layer**: integrating **Gemini** so stakeholders can ask questions in natural language and receive clear, decision-oriented answers.
- **Frontend-backend integration**: building a dashboard that stays robust under API errors (network/CORS), and designing consistent response shapes.
- **CORS and browser realities**: dealing with preflight requests and documenting the fix (`frontend-main/CORS_FIX.md`).

## API overview

The backend exposes endpoints like:
- `GET /health`
- `GET /shap_global`
- `GET /cluster-report`
- `GET /predict-scenario?query=...`
- `POST /interpret`
- `POST /interpret-question`

See full details in `backend-main/API_DOCUMENTATION.md`.

## Run locally

### 1) Backend (FastAPI)

```bash
cd backend-main
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set your Gemini key (either via `.env` or environment variable):

```bash
export GOOGLE_API_KEY="your_key_here"
```

Start the API:

```bash
cd backend-main
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

Open:
- Swagger UI: `http://127.0.0.1:8000/docs`

### 2) Frontend (React dashboard)

```bash
cd frontend-main
npm install
npm run dev
```

Open:
- `http://localhost:5173`

## Repo structure

```
.
├── backend-main/          # FastAPI + ML pipeline + SHAP + Gemini integration
└── frontend-main/         # React dashboard (Vite + Tailwind)
```

## Notes

- This project was developed for the **Schneider Electric Challenge**.
- If you see browser errors related to preflight requests, check `frontend-main/CORS_FIX.md`.

