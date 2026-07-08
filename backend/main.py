from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.database import test_connection

import os
from dotenv import load_dotenv
load_dotenv()

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


from fastapi import status


from backend.models import (
    UserRegister,
    UserLogin,
    TransactionRequest
)

from backend.auth import (
    register_user,
    authenticate_user,
    get_user_profile,
    is_admin
)

from backend.predict import (
    predict_transaction
)

from backend.transaction_service import (
    save_transaction,
    get_user_transactions,
    get_admin_stats,
    get_model_metrics,
    get_all_transactions,
    get_recent_transactions
)

from backend.mail_service import (
    send_welcome_email,
)


# =====================================================
# FASTAPI APP
# =====================================================

app = FastAPI(
    title="Credit Card Fraud Detection API",
    version="1.0.0",
    description="Real-Time Fraud Detection System"
)

# =====================================================
# CORS
# =====================================================

FRONTEND_URL = os.getenv(
    "FRONTEND_URL",
    "http://localhost:8501"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    logger.info("Starting Fraud Detection API...")

    try:
        test_connection()
        logger.info("Database Connected")
    except Exception:
        logger.exception("Database Connection Failed")
        raise
# =====================================================
# ROOT
# =====================================================

@app.get("/")
def root():
    

    return {
    "service": app.title,
    "version": app.version,
    "status": "running",
    "docs": "/docs"
}

# =====================================================
# REGISTER
# =====================================================

@app.post(
            "/register",
            status_code=status.HTTP_201_CREATED,
            tags=["Authentication"]
        )
def register(user: UserRegister):

    result = register_user(
        username=user.username,
        email=user.email,
        password=user.password
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    # Send welcome email
    try:
        send_welcome_email(
            user.username,
            user.email
        )
    except Exception:
        logger.exception("Failed to send welcome email.")

    return result

# =====================================================
# LOGIN
# =====================================================

@app.post("/login", tags=["Authentication"])
def login(user: UserLogin):

    result = authenticate_user(
        username=user.username,
        password=user.password
    )

    if not result["success"]:

        raise HTTPException(
            status_code=401,
            detail=result["message"]
        )

    return result

# =====================================================
# USER PROFILE
# =====================================================

@app.get("/profile/{username}")
def profile(username: str):

    user = get_user_profile(username)

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user

# =====================================================
# FRAUD PREDICTION
# =====================================================

@app.post("/predict", tags=["Fraud Detection"])
def predict(transaction: TransactionRequest):

    data = transaction.model_dump()

    try:
        result = predict_transaction(data)

    except Exception:
        logger.exception("Prediction failed.")
        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        )

    prediction = result["prediction"]
    probability = result["fraud_probability"]

    # -----------------------------------------
    # SAVE TRANSACTION
    # -----------------------------------------
    try:
        transaction_id = save_transaction(
        username=transaction.username,
        transaction_data=data,
        fraud_probability=probability,
        prediction=prediction
        )
    except Exception:
        logger.exception("Transaction save failed")
        raise HTTPException(
                            status_code=500,
                            detail="Database error"
                            )


    result["transaction_id"] = transaction_id

    return result

# =====================================================
# USER TRANSACTION HISTORY
# =====================================================

@app.get(
    "/transactions/{username}",
    tags=["Transactions"]
)
def transaction_history(username: str):

    return get_user_transactions(
        username
    )

# =====================================================
# ALL TRANSACTIONS (ADMIN)
# =====================================================

@app.get("/admin/transactions")
def admin_transactions():

    return get_all_transactions()

# =====================================================
# ADMIN STATS
# =====================================================

@app.get(
    "/admin/stats",
    tags=["Admin"]
)
def admin_stats():
    return get_admin_stats()

# =====================================================
# MODEL METRICS
# =====================================================

@app.get("/model-metrics")
def model_metrics():

    return get_model_metrics()

# =====================================================
# HEALTH CHECK
# =====================================================

@app.get(
    "/health",
    tags=["System"]
)
def health():

    return {
    "status": "healthy",
    "service": app.title,
    "version": app.version,
    "database": "connected"
}

# =====================================================
# ADMIN CHECK
# =====================================================

@app.get("/admin/check/{username}")
def admin_check(username: str):

    return {
        "username": username,
        "is_admin": is_admin(username)
    }

# =====================================================
# Admin recent transaction
# =====================================================
    
@app.get("/admin/recent-transactions")
def recent_transactions():

    return get_recent_transactions()