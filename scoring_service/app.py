from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd

app = FastAPI(title="FORESIGHT Scoring Service")

DATA_PATH = "outputs/foresight_master_data.csv"

data = pd.read_csv(DATA_PATH)


class PredictionRequest(BaseModel):
    store_id: str
    product_id: str


@app.get("/")
def home():
    return {
        "service": "FORESIGHT Scoring Service",
        "status": "running"
    }


@app.post("/predict")
def predict(request: PredictionRequest):

    result = data[
        (data["Store ID"].astype(str) == request.store_id)
        & (data["Product ID"].astype(str) == request.product_id)
    ]

    if result.empty:
        return {
            "error": "Store ID and Product ID not found"
        }

    row = result.iloc[0]

    return {
        "store_id": str(row["Store ID"]),
        "product_id": str(row["Product ID"]),
        "category": str(row["Category"]),
        "forecast_demand": float(row["Total_Forecast_Demand"]),
        "current_inventory": float(row["Current_Inventory"]),
        "risk_score": float(row["Risk_Score"]),
        "risk_level": str(row["Overall_Risk"]),
        "stockout_risk": str(row["Stockout_Risk"]),
        "recommendation": str(row["Recommendation"])
    }