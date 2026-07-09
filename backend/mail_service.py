import os
import resend
from dotenv import load_dotenv
import logging

from backend.database import execute_query

logger = logging.getLogger(__name__)

load_dotenv()

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
FROM_EMAIL = os.getenv("FROM_EMAIL", "onboarding@resend.dev")

if not RESEND_API_KEY:
    raise ValueError("RESEND_API_KEY not found.")

resend.api_key = RESEND_API_KEY


def send_email(receiver_email: str, subject: str, html_body: str):
    try:
        resend.Emails.send(
            {
                "from": FROM_EMAIL,
                "to": [receiver_email],
                "subject": subject,
                "html": html_body,
            }
        )

        logger.info("Email sent successfully.")
        return True

    except Exception:
        logger.exception("Email sending failed.")
        return False


def send_welcome_email(username: str, email: str):

    subject = "Welcome to Credit Card Fraud Detection Platform"

    html_body = f"""
    <div style="max-width:600px;margin:auto;padding:20px;font-family:Arial;">
        <h2>Welcome {username}</h2>

        <p>Your account has been created successfully.</p>

        <p>You can now login and monitor your transactions.</p>
    </div>
    """

    return send_email(email, subject, html_body)


def send_fraud_alert_email(
    user_id,
    username,
    email,
    amount,
    probability,
    transaction_id=None,
):

    subject = "🚨 Fraud Alert Detected"

    html_body = f"""
    <h2 style="color:red;">Fraud Alert</h2>

    <p>Dear {username},</p>

    <p>A suspicious transaction has been detected.</p>

    <table border="1" cellpadding="8">
        <tr>
            <td>Transaction ID</td>
            <td>{transaction_id}</td>
        </tr>

        <tr>
            <td>Amount</td>
            <td>₹{amount:,.2f}</td>
        </tr>

        <tr>
            <td>Fraud Probability</td>
            <td>{probability:.2%}</td>
        </tr>
    </table>

    <p>
        If this was not you,
        contact your bank immediately.
    </p>
    """

    success = send_email(
        email,
        subject,
        html_body,
    )

    if transaction_id is not None:
        log_alert(
            user_id=user_id,
            transaction_id=transaction_id,
            probability=probability,
            status="open",
        )

    return success


def log_alert(
    user_id,
    transaction_id,
    probability,
    status,
):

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
                status,
            ),
        )

    except Exception:
        logger.exception("Failed to log fraud alert.")