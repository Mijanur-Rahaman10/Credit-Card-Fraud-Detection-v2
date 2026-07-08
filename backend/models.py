from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

from typing import Literal

from typing import Annotated
from pydantic import StringConstraints

# =====================================================
# USER REGISTRATION
# =====================================================
Username = Annotated[
    str,
    StringConstraints(
        pattern=r"^[A-Za-z0-9_ ]{3,30}$"
    )
    ]

class UserRegister(BaseModel):
    username: Username

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=100
    )


# =====================================================
# USER LOGIN
# =====================================================

class UserLogin(BaseModel):
    
    username: Username

    password: str = Field(
        min_length=8,
        max_length=100
    )


# =====================================================
# TRANSACTION INPUT
# =====================================================

class TransactionRequest(BaseModel):

    username: Username

    Transaction_Amount: float = Field(gt=0)

    Transaction_Type: str = Field(max_length=50)

    Timestamp: datetime

    Account_Balance: float = Field(ge=0)

    Device_Type: str = Field(max_length=50)

    Location: str = Field(max_length=100)


    Merchant_Category: str = Field(max_length=100)

    IP_Address_Flag: Literal[0, 1]

    Previous_Fraudulent_Activity: Literal[0, 1]

    Daily_Transaction_Count: int = Field(ge=0)

    Avg_Transaction_Amount_7d: float = Field(ge=0)

    Failed_Transaction_Count_7d: int = Field(ge=0)

    Card_Type: str = Field(max_length=30)

    Card_Age: float = Field(ge=0)

    Transaction_Distance: float = Field(ge=0)

    Authentication_Method: str = Field(max_length=30)
    
    Risk_Score: int = Field(
        ge=0,
        le=100
    )


# =====================================================
# PREDICTION RESPONSE
# =====================================================

class PredictionResponse(BaseModel):

    prediction: Literal[0, 1]

    fraud_probability: float = Field(
        ge=0,
        le=1
    )

    transaction_id: int

    message: str


# =====================================================
# USER PROFILE
# =====================================================

class UserProfile(BaseModel):

    id: int

    username: str

    email: EmailStr

    role: str

    is_active: bool

    created_at: datetime


# =====================================================
# TRANSACTION HISTORY
# =====================================================

class TransactionResponse(BaseModel):

    id: int

    # user_id: int

    transaction_amount: float

    fraud_probability: float

    prediction: int

    transaction_time: datetime


# =====================================================
# FRAUD ALERT RESPONSE
# =====================================================

class FraudAlertResponse(BaseModel):

    id: int

    # transaction_id: int

    # user_id: int

    fraud_probability: float

    alert_status: str

    created_at: datetime


# =====================================================
# ADMIN STATS
# =====================================================

class AdminStats(BaseModel):

    total_users: int

    total_transactions: int

    fraud_transactions: int

    safe_transactions: int

    alerts_sent: int


# =====================================================
# MODEL METRICS
# =====================================================

class ModelMetrics(BaseModel):

    accuracy: float

    precision_score: float

    recall_score: float

    f1_score: float

    model_version: str | None = None

    roc_auc: float | None = None

    threshold_used: float | None = None


# =====================================================
# GENERIC MESSAGE RESPONSE
# =====================================================

class MessageResponse(BaseModel):

    success: bool

    message: str