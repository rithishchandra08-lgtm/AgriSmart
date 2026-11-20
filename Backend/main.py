
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd

# 1. Create FastAPI application
app = FastAPI(title="AgriSmart Crop Recommendation API")

# 2. Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Load trained ML model
model_data = joblib.load("crop_recommendation.pkl")

model = model_data["model"]
features = model_data["features"]

print("Model loaded successfully!")
print("Model features:", features)


# 4. Define input data structure
class CropInput(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    soil_salinity: float
    rainfall: float


# 5. Home route
@app.get("/")
def home():
    return {
        "message": "AgriSmart Crop Recommendation API is running!"
    }


# 6. Crop prediction route
@app.post("/predict")
def predict_crop(data: CropInput):

    input_data = pd.DataFrame([{
        "N": data.N,
        "P": data.P,
        "K": data.K,
        "temperature": data.temperature,
        "humidity": data.humidity,
        "ph": data.ph,
        "soil_salinity": data.soil_salinity,
        "rainfall": data.rainfall
    }])

    # Arrange inputs in the exact model feature order
    input_data = input_data[features]

    prediction = model.predict(input_data)

    return {
        "predicted_crop": str(prediction[0])
    }
