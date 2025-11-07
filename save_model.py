import joblib
import os

print("📂 Current working directory:", os.getcwd())

try:
    print("🔍 Loading model...")
    old_model = joblib.load("house_price_model_10features.pkl")
    print("✅ Model loaded successfully!")

    print("💾 Saving local version...")
    joblib.dump(old_model, "house_price_model_10features_local.pkl")
    print("✅ Model re-saved successfully as 'house_price_model_10features_local.pkl'")

except Exception as e:
    print("❌ Error while loading/saving model:", str(e))
