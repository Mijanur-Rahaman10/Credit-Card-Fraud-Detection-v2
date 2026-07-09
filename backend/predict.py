from pathlib import Path
import joblib
import pandas as pd

import logging

from pathlib import Path
import os

logger = logging.getLogger(__name__)


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = Path(
    os.getenv(
        "MODEL_PATH",
        str(BASE_DIR / "Model" / "rf.pkl")
    )
)

try:
    model = joblib.load(MODEL_PATH)
    logger.info("Random Forest model loaded successfully.")
except Exception:
    logger.exception("Failed to load Random Forest model.")
    model = None

def create_features(
    df: pd.DataFrame
) -> pd.DataFrame:

    df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="raise"
)

    df["Hour"] = (
        df["Timestamp"].dt.hour
    )

    df["DayOfWeek"] = (
        df["Timestamp"].dt.dayofweek
    )

    df["Month"] = (
        df["Timestamp"].dt.month
    )

    df["Night_Flag"] = (
        (
            df["Hour"] < 6
        )
        |
        (
            df["Hour"] > 22
        )
    ).astype(int)

    df["Is_Weekend"] = (
        df["DayOfWeek"] >= 5
    ).astype(int)

    df["Amount_vs_Avg7d"] = (
        df["Transaction_Amount"]
        /
        (
            df["Avg_Transaction_Amount_7d"]
            + 1
        )
    )

    df["Balance_Used_Ratio"] = (
        df["Transaction_Amount"]
        /
        (
            df["Account_Balance"]
            + 1
        )
    )

    return df

def predict_transaction(
    data: dict
) -> dict:

    if model is None:
        raise RuntimeError("Prediction model is not available.")

    try:

        df = pd.DataFrame([data])

        required_columns = [
                            "Timestamp",
                            "Transaction_Amount",
                            "Avg_Transaction_Amount_7d",
                            "Account_Balance",
                        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required fields: {', '.join(missing)}"
            )
            
        df = create_features(df)
        
        probability = float(
            model.predict_proba(df)[0][1]
        )

        prediction = (
            1 if probability >= 0.50
            else 0
        )

        message = (
            "Fraudulent Transaction Detected"
            if prediction == 1
            else "Legitimate Transaction"
        )

        risk_level = get_risk_level(probability)

        return {
            "prediction": prediction,
            "fraud_probability": round(probability, 4),
            "risk_level": risk_level,
            "message": message
}

    except Exception as e:
        logger.exception("Prediction failed.")
        raise RuntimeError("Prediction failed.") from e


def get_risk_level(
    probability: float
) -> str:

    if probability >= 0.90:
        return "Critical"
    elif probability >= 0.75:
        return "High"
    elif probability >= 0.50:
        return "Medium"
    else:
        return "Low"