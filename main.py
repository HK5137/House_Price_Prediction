from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import joblib
import pandas as pd
import os
from fastapi import Request, HTTPException

app = FastAPI()

# ✅ Allow frontend access (CORS)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # or ["http://127.0.0.1:5500"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ✅ Load ML Model and Columns
model = joblib.load("house_price_model_10features_local.pkl")
columns = joblib.load("model_columns_10.pkl")
print("✅ ML model loaded successfully!")


@app.get("/")
def home():
    return {"message": "🏡 FastAPI backend is running!"}


# 🧠 1. Predict Price & Rent
@app.post("/predict")


async def predict(data: dict):
    try:
        df = pd.DataFrame([data])
        df = df.reindex(columns=columns, fill_value=0)
        price = float(model.predict(df)[0])
        rent = float(price * 0.009)

        # ✨ Full auto description using all features
        desc = (
    f"🏠 House Details:\n"
    f"⭐ Overall Quality: {int(data.get('OverallQual', 0))}/10\n"
    f"📏 Living Area: {int(data.get('GrLivArea', 0))} sq ft\n"
    f"🏗️ Year Built: {int(data.get('YearBuilt', 0))}\n"
    f"🚗 Garage: {int(data.get('GarageCars', 0))} car(s), {int(data.get('GarageArea', 0))} sq ft\n"
    f"🏠 Basement: {int(data.get('TotalBsmtSF', 0))} sq ft, {int(data.get('BsmtFullBath', 0))} full bath(s)\n"
    f"🍽️ Kitchen Quality: {int(data.get('KitchenQual', 0))}/5\n"
    f"🏡 Exterior Quality: {int(data.get('ExterQual', 0))}/5\n"
    f"🌳 Lot Area: {int(data.get('LotArea', 0))} sq ft\n"
    f"💰 Estimated Price: ₹{round(price, 2):,.0f}\n"
    f"🏘️ Estimated Rent: ₹{round(rent, 2):,.0f} / month"
)


        return {
            "predicted_price": round(price, 2),
            "estimated_rent": round(rent, 2),
            "auto_description": desc
        }

    except Exception as e:
        return {"error": str(e)}

from pydantic import BaseModel

class Listing(BaseModel):
    title: str
    description: str
    price: float
    city: str


# 🏠 2. Seller adds a new property listing
@app.post("/add_listing")
async def add_listing(request: Request):
    try:
        data = await request.json()
        title = data.get("title")
        description = data.get("description")
        price = data.get("price")
        city = data.get("city")

        if not all([title, description, price, city]):
            raise HTTPException(status_code=400, detail="Missing required fields")

        # ✅ Ensure database and table exist
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                description TEXT,
                price REAL,
                city TEXT
            )
        """)
        conn.commit()

        cursor.execute(
            "INSERT INTO listings (title, description, price, city) VALUES (?, ?, ?, ?)",
            (title, description, price, city),
        )
        conn.commit()
        conn.close()

        return {"message": "✅ Listing added successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 🏘️ 3. View all listings (for buyers)
@app.get("/get_listings/")
def get_listings():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            price REAL,
            city TEXT
        )
    """)
    conn.commit()

    cursor.execute("SELECT * FROM listings")
    listings = [
        {"id": row[0], "title": row[1], "description": row[2], "price": row[3], "city": row[4]}
        for row in cursor.fetchall()
    ]
    conn.close()
    return {"listings": listings}


# 💰 4. Buyers can make offers on properties
@app.post("/make_offer/")
def make_offer(
    property_id: int = Form(...),
    buyer_name: str = Form(...),
    offer_price: float = Form(...)
):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS offers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id INTEGER,
            buyer_name TEXT,
            offer_price REAL
        )
    """)
    conn.commit()

    cursor.execute(
        "INSERT INTO offers (property_id, buyer_name, offer_price) VALUES (?, ?, ?)",
        (property_id, buyer_name, offer_price),
    )
    conn.commit()
    conn.close()
    return {"message": "✅ Offer submitted successfully!"}
