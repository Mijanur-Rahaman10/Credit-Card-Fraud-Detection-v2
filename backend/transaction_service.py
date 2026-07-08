from backend.database import (
    execute_query,
    fetch_one,
    fetch_all
)

from backend.mail_service import (
    send_fraud_alert_email
)

from backend.auth import (
    get_user_profile
)

import logging

logger = logging.getLogger(__name__)

# =====================================================
# SAVE TRANSACTION
# =====================================================

def save_transaction(
    username: str,
    transaction_data: dict,
    fraud_probability: float,
    prediction: int
) -> int:

    user = get_user_profile(username)

    if not user:
        raise RuntimeError("User not found")

    user_id = user["id"]

    query = """
    INSERT INTO transactions
    (
        user_id,
        transaction_amount,
        transaction_type,
        account_balance,
        device_type,
        location,
        merchant_category,
        ip_address_flag,
        previous_fraudulent_activity,
        daily_transaction_count,
        avg_transaction_amount_7d,
        failed_transaction_count_7d,
        card_type,
        card_age,
        transaction_distance,
        authentication_method,
        risk_score,
        fraud_probability,
        prediction
    )
    VALUES
    (
        %s,%s,%s,%s,%s,%s,%s,%s,%s,
        %s,%s,%s,%s,%s,%s,%s,%s,%s,%s
    )
    """

    transaction_id = execute_query(
        query,
        (
            user_id,
            transaction_data.get("Transaction_Amount"),
            transaction_data.get("Transaction_Type"),
            transaction_data.get("Account_Balance"),
            transaction_data.get("Device_Type"),
            transaction_data.get("Location"),
            transaction_data.get("Merchant_Category"),
            transaction_data.get("IP_Address_Flag"),
            transaction_data.get("Previous_Fraudulent_Activity"),
            transaction_data.get("Daily_Transaction_Count"),
            transaction_data.get("Avg_Transaction_Amount_7d"),
            transaction_data.get("Failed_Transaction_Count_7d"),
            transaction_data.get("Card_Type"),
            transaction_data.get("Card_Age"),
            transaction_data.get("Transaction_Distance"),
            transaction_data.get("Authentication_Method"),
            transaction_data.get("Risk_Score"),
            fraud_probability,
            prediction
        )
    )
    ###
    ### deleted
    # print(f"Transaction saved with ID: {transaction_id}")
    # print(f"Prediction: {prediction}")

    if int(prediction) == 1:
        # print("Fraud detected. Calling send_fraud_alert_email()...")
        try:

            send_fraud_alert_email(
                user_id=user["id"],
                username=user["username"],
                email=user["email"],
                amount=transaction_data.get(
                    "Transaction_Amount"
                ),
                probability=fraud_probability,
                transaction_id=transaction_id
            )

        except Exception:
            logger.exception("Failed to send fraud alert email.")

    return transaction_id

# =====================================================
# USER TRANSACTION HISTORY
# =====================================================

def get_user_transactions(
    username: str,
    limit: int = 50
) -> list:

    query = """
    SELECT
        t.id,
        t.transaction_amount,
        t.fraud_probability,
        t.prediction,
        t.transaction_time
    FROM transactions t
    JOIN users u
        ON t.user_id = u.id
    WHERE u.username = %s
    ORDER BY t.transaction_time DESC
    LIMIT %s
    """

    return fetch_all(
        query,
        (
            username,
            limit
        )
    )


# =====================================================
# ALL TRANSACTIONS
# =====================================================

def get_all_transactions(
    limit: int = 100
) -> list:

    query = """
    SELECT
        t.id,
        u.username,
        t.transaction_amount,
        t.fraud_probability,
        t.prediction,
        t.transaction_time
    FROM transactions t
    JOIN users u
        ON t.user_id = u.id
    ORDER BY t.transaction_time DESC
    LIMIT %s
    """

    return fetch_all(
        query,
        (limit,)
    )


# =====================================================
# RECENT TRANSACTIONS
# =====================================================

def get_recent_transactions(
    limit: int = 10
) -> list:

    query = """
    SELECT
        t.id,
        u.username,
        t.transaction_amount,
        t.fraud_probability,
        t.prediction,
        t.transaction_time
    FROM transactions t
    JOIN users u
        ON t.user_id = u.id
    ORDER BY t.transaction_time DESC
    LIMIT %s
    """

    return fetch_all(
        query,
        (limit,)
    )


# =====================================================
# TOTAL USERS
# =====================================================

def get_total_users() -> int:

    query = """
    SELECT COUNT(*) AS total
    FROM users
    """

    result = fetch_one(query)

    return result["total"]


# =====================================================
# TOTAL TRANSACTIONS
# =====================================================

def get_total_transactions() -> int:

    query = """
    SELECT COUNT(*) AS total
    FROM transactions
    """

    result = fetch_one(query)
    return result["total"] if result else 0


# =====================================================
# FRAUD TRANSACTIONS
# =====================================================

def get_total_fraud_transactions() -> int:

    query = """
    SELECT COUNT(*) AS total
    FROM transactions
    WHERE prediction = 1
    """

    result = fetch_one(query)

    return result["total"] if result else 0


# =====================================================
# SAFE TRANSACTIONS
# =====================================================

def get_total_safe_transactions() -> int:

    query = """
    SELECT COUNT(*) AS total
    FROM transactions
    WHERE prediction = 0
    """

    result = fetch_one(query)

    return result["total"] if result else 0


# =====================================================
# FRAUD RATE
# =====================================================

def get_fraud_rate() -> float:

    total = get_total_transactions()

    fraud = get_total_fraud_transactions()

    if total == 0:

        return 0

    return round(
        (fraud / total) * 100,
        2
    )


# =====================================================
# TOTAL ALERTS
# =====================================================

def get_total_alerts() -> int:

    query = """
    SELECT COUNT(*) AS total
    FROM fraud_alerts
    """

    result = fetch_one(query)

    return result["total"] if result else 0


# =====================================================
# RECENT FRAUD ALERTS
# =====================================================

def get_recent_alerts(
    limit: int = 20
) -> list:

    query = """
    SELECT
        fa.id,
        u.username,
        u.email,
        fa.fraud_probability,
        fa.alert_status,
        fa.created_at
    FROM fraud_alerts fa
    JOIN users u
        ON fa.user_id = u.id
    ORDER BY fa.created_at DESC
    LIMIT %s
    """

    return fetch_all(
        query,
        (limit,)
    )


# =====================================================
# ADMIN DASHBOARD STATS
# =====================================================

def get_admin_stats() -> dict:

    return {

        "total_users":
        get_total_users(),

        "total_transactions":
        get_total_transactions(),

        "fraud_transactions":
        get_total_fraud_transactions(),

        "safe_transactions":
        get_total_safe_transactions(),

        "alerts_sent":
        get_total_alerts(),

        "fraud_rate":
        get_fraud_rate()
    }


# =====================================================
# USER DASHBOARD STATS
# =====================================================

def get_user_stats(
    username: str
) -> dict:

    total_query = """
    SELECT COUNT(*) AS total
    FROM transactions t
    JOIN users u
        ON t.user_id = u.id
    WHERE u.username = %s
    """

    fraud_query = """
    SELECT COUNT(*) AS total
    FROM transactions t
    JOIN users u
        ON t.user_id = u.id
    WHERE u.username = %s
    AND t.prediction = 1
    """

    total_result = fetch_one(total_query, (username,))
    fraud_result = fetch_one(fraud_query, (username,))

    return {
        "total_transactions": total_result["total"] if total_result else 0,
        "fraud_transactions": fraud_result["total"] if fraud_result else 0,
    }


# =====================================================
# MODEL METRICS
# =====================================================

def get_model_metrics() -> dict:

    query = """
    SELECT
        accuracy,
        precision_score,
        recall_score,
        f1_score
    FROM model_metrics
    ORDER BY id DESC
    LIMIT 1
    """

    result = fetch_one(query)

    if not result:

        return {
            "accuracy": 0,
            "precision_score": 0,
            "recall_score": 0,
            "f1_score": 0
        }

    return result