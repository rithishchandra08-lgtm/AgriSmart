import certifi
import mysql.connector
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import joblib
import pandas as pd
import os
import traceback

load_dotenv(Path(__file__).resolve().parent / ".env")

app = FastAPI(title="AgriSmart Crop Recommendation API")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

model_data = joblib.load(Path(__file__).resolve().parent / "crop_recommendation.pkl")
model = model_data["model"]
features = model_data["features"]
print("Model loaded successfully!")
print("Model features:", features)

class CropInput(BaseModel):
    N: float
    P: float
    K: float
    temperature: float
    humidity: float
    ph: float
    soil_salinity: float
    rainfall: float

@app.get("/")
def home():
    return {"message": "AgriSmart Crop Recommendation API is running!"}



def get_db_connection():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )


def close_db(cursor, connection):
    if cursor is not None:
        try:
            cursor.close()
        except Exception:
            traceback.print_exc()
    if connection is not None:
        try:
            connection.close()
        except Exception:
            traceback.print_exc()

@app.post("/predict")
def predict_crop(data: CropInput):
    input_data = pd.DataFrame([dict(data)])[features]
    predicted_crop = str(model.predict(input_data)[0])
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""INSERT INTO prediction_history
            (nitrogen, phosphorus, potassium, temperature, humidity,
             ph, soil_salinity, rainfall, recommended_crop)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (data.N, data.P, data.K, data.temperature, data.humidity,
             data.ph, data.soil_salinity, data.rainfall, predicted_crop))
        connection.commit()
        print("Prediction saved successfully:", predicted_crop)
    except Exception as error:
        traceback.print_exc()
        if connection is not None:
            try:
                connection.rollback()
            except Exception:
                traceback.print_exc()
        raise HTTPException(status_code=500, detail="Crop was predicted, but saving it to the database failed. Check the Backend Terminal.") from error
    finally:
        close_db(cursor, connection)
    return {"predicted_crop": predicted_crop, "database_saved": True}

@app.get("/history")
def prediction_history():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""SELECT id, nitrogen, phosphorus, potassium,
            temperature, humidity, ph, soil_salinity, rainfall,
            recommended_crop, created_at
            FROM prediction_history ORDER BY id DESC""")
        return cursor.fetchall()
    except Exception as error:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Unable to load history.") from error
    finally:
        close_db(cursor, connection)
