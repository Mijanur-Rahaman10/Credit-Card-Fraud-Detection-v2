import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

from backend.database import execute_query

import logging

logger = logging.getLogger(__name__)

# =====================================================
# LOAD ENV
# =====================================================

load_dotenv()

SENDER_EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")

if not SENDER_EMAIL or not APP_PASSWORD:
    raise ValueError(
        "EMAIL or APP_PASSWORD missing in .env"
    )

# =====================================================
# SEND EMAIL
# =====================================================

def send_email(
    receiver_email: str,
    subject: str,
    html_body: str
):

    try:

        msg = MIMEMultipart()

        msg["From"] = SENDER_EMAIL
        msg["To"] = receiver_email
        msg["Subject"] = subject

        msg.attach(
            MIMEText(
                html_body,
                "html"
            )
        )

        with smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30) as server:

            server.starttls()

            server.login(
                SENDER_EMAIL,
                APP_PASSWORD
            )

            server.send_message(msg)

        return True

    except Exception:

        logger.exception("Email sending failed.")

        return False

# =====================================================
# WELCOME EMAIL
# =====================================================

def send_welcome_email(
    username: str,
    email: str
) -> bool:

    subject = "Welcome to Credit Card Fraud Detection Platform"

    html_body = f"""
    <div style="
    max-width:600px;
    margin:auto;
    padding:20px;
    font-family:Arial;
    border-radius:10px;
    border:1px solid #ddd;
    ">

    <h2 style="color:#2E86DE;">
    Welcome {username}
    </h2>

    <p>
    Your account has been created successfully.
    </p>

    <hr>

    <p>
    You can now login and monitor your transactions in real time.
    </p>

    </div>
    """

    return send_email(
        email,
        subject,
        html_body
    )

# =====================================================
# FRAUD ALERT EMAIL
# =====================================================

def send_fraud_alert_email(
    user_id: int,
    username: str,
    email: str,
    amount: float,
    probability: float,
    transaction_id=None
):

    subject = "🚨 Fraud Alert Detected"

    html_body = f"""
    <html>

    <body>

    <h2 style="color:red;">
    Fraud Alert
    </h2>

    <p>
    Dear {username},
    </p>

    <p>
    A potentially fraudulent transaction
    has been detected.
    </p>

    <table border="1"
           cellpadding="10"
           cellspacing="0">
           
        <tr>
            <td>
            Transaction ID
            </td>

            <td>
            {transaction_id}
            </td>
        </tr>

        <tr>
            <td>
            Amount
            </td>

            <td>
            ₹{amount:,.2f}
            </td>
        </tr>

        <tr>
            <td>
            Fraud Probability
            </td>

            <td>
            {probability:.2%}
            </td>
        </tr>

    </table>

    <br>

    <p>
    If this transaction was not performed by you,
    please contact your bank immediately.
    </p>

    <hr>

    <p>
    Automated Fraud Monitoring System
    </p>

    </body>

    </html>
    """

    success = send_email(
        email,
        subject,
        html_body
    )
    # print(f"Email sent: {success}")
    # print(f"transaction_id = {transaction_id}")
    # print(f"user_id = {user_id}")

    if transaction_id is not None:
        # print("Calling log_alert()...")

        log_alert(
            user_id=user_id,
            transaction_id=transaction_id,
            probability=probability,
            status="open"
        )

    return success
# =====================================================
# LOG ALERT
# =====================================================

def log_alert(
    user_id: int,
    transaction_id: int,
    probability: float,
    status: str
):
    # print("Inside log_alert()")

    query = """
    INSERT INTO fraud_alerts
    (
        transaction_id,
        user_id,
        fraud_probability,
        alert_status
    )
    VALUES
    (
        %s,
        %s,
        %s,
        %s
    )
    """

    try:

        execute_query(
            query,
            (
                transaction_id,
                user_id,
                probability,
                status
            )
        )
        # print("Fraud alert inserted successfully.")

    except Exception:

        logger.exception("Failed to log fraud alert.")
# =====================================================
# TEST EMAIL
# =====================================================

#remove before deploy
# if __name__ == "__main__":

#     send_welcome_email(
#         username="Test User",
#         email=SENDER_EMAIL
#     )