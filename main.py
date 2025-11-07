from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import joblib
import pandas as pd
import os

# Initialize FastAPI app
app = FastAPI(title="🏡 House Price & Rent Predictor")


origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # allow Live Server URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Load model and column order
model = joblib.load("house_price_model_10features_local.pkl")
columns = joblib.load("model_columns_10.pkl")

# Serve static frontend files
frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
app.mount("/frontend", StaticFiles(directory=frontend_dir), name="frontend")

# Home route: serve your frontend HTML
from fastapi.responses import FileResponse
import os

@app.get("/")
def serve_home():
    # Path to your frontend/index.html file
    index_path = os.path.join("frontend", "index.html")
    return FileResponse(index_path)


# Test endpoint
@app.get("/status")
def root():
    return {"message": "🏡 FastAPI backend & frontend are running together!"}

# Prediction route
@app.post("/predict")
async def predict(request: Request):
    data = await request.json()
    df = pd.DataFrame([data])
    df = df.reindex(columns=columns, fill_value=0)
    price = model.predict(df)[0]
    rent = price * 0.009
    return {
        "predicted_price": round(price, 2),
        "estimated_rent": round(rent, 2)
    }
