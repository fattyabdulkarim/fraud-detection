
# Import the libraries needed to build the API
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel


# Create the FastAPI application
app = FastAPI(
    title="Fraud Detection API",
    description="API for predicting potentially fraudulent transactions",
    version="1.0.0"
)


# Load the saved model from the Notebook folder
# Locate the saved model in the same folder as this file
MODEL_PATH = Path(__file__).parent / "fraud_detection_model.joblib"
model = joblib.load(MODEL_PATH)


# Define the 25 transaction features expected by the model
class Transaction(BaseModel):
    home_country: str
    source_currency: str
    dest_currency: str
    channel: str
    amount_src: float
    amount_usd: float
    fee: float
    exchange_rate_src_to_dest: float
    new_device: bool
    ip_country: str
    location_mismatch: bool
    ip_risk_score: float
    kyc_tier: str
    account_age_days: float
    device_trust_score: float
    chargeback_history_count: int
    risk_score_internal: float
    txn_velocity_1h: float
    txn_velocity_24h: float
    corridor_risk: float
    fee_percentage: float
    usd_rate: float
    transaction_hour: int
    transaction_day: int
    is_weekend: int


# Create a simple home endpoint to confirm the API is running
@app.get("/")
def home():
    return {"message": "Fraud Detection API is running"}


# Create an endpoint that accepts transaction data and predicts fraud
@app.post("/predict")
def predict(transaction: Transaction):

    # Convert the submitted transaction into a DataFrame
    transaction_data = pd.DataFrame([transaction.model_dump()])

    # Predict whether the transaction is fraudulent
    prediction = model.predict(transaction_data)[0]

    # Calculate the model's estimated fraud probability
    probability = model.predict_proba(transaction_data)[0][1]

    # Return the prediction and probability as a response
    return {
        "is_fraud": int(prediction),
        "fraud_probability": round(float(probability), 4)
    }


@app.get("/health")
def health():
    return {"status": "ok"}
