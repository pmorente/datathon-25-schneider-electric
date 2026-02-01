# CORS Configuration Fix for Backend

The backend is returning `405 Method Not Allowed` for OPTIONS requests. This is a CORS preflight issue.

## Solution: Add CORS Middleware to Backend

Add this to your `api.py` file (or wherever your FastAPI app is defined):

```python
from fastapi.middleware.cors import CORSMiddleware

# Add this AFTER creating your app instance
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://localhost:3000",  # If using Create React App
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Make sure OPTIONS is included
    allow_headers=["*"],
)
```

## Full Example

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods including OPTIONS
    allow_headers=["*"],
)

# Your routes here...
@app.get("/health")
async def health():
    return {"status": "healthy"}
```

## Alternative: Manual OPTIONS Handler (if middleware doesn't work)

If the middleware doesn't work, you can manually handle OPTIONS requests:

```python
@app.options("/{full_path:path}")
async def options_handler(full_path: str):
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
        "Access-Control-Allow-Headers": "*",
    }
```

## Verify CORS is Working

After adding CORS, test with:

```bash
curl -X OPTIONS http://127.0.0.1:8000/shap_global \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: GET" \
  -v
```

You should see `200 OK` instead of `405 Method Not Allowed`.

