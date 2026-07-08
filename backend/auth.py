from passlib.context import CryptContext
from email_validator import validate_email, EmailNotValidError

import re

USERNAME_PATTERN = r"^[A-Za-z0-9_ ]{3,30}$"

import logging

logger = logging.getLogger(__name__)


from backend.database import (
    execute_query,
    fetch_one,
    fetch_all
)

# =====================================================
# PASSWORD CONFIGURATION
# =====================================================

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# =====================================================
# HASH PASSWORD
# =====================================================

def hash_password(password: str) -> str:

    return pwd_context.hash(password)

# =====================================================
# VERIFY PASSWORD
# =====================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:

    return pwd_context.verify(
        plain_password,
        hashed_password
    )

# =====================================================
# CHECK USERNAME EXISTS
# =====================================================

def username_exists(username: str) -> bool:

    query = """
    SELECT id
    FROM users
    WHERE username = %s
    """

    user = fetch_one(
        query,
        (username,)
    )

    return user is not None

# =====================================================
# CHECK EMAIL EXISTS
# =====================================================

def email_exists(email: str) -> bool:

    query = """
    SELECT id
    FROM users
    WHERE email = %s
    """

    user = fetch_one(
        query,
        (email,)
    )

    return user is not None

# =====================================================
# REGISTER USER
# =====================================================

def register_user(
    username: str,
    email: str,
    password: str,
    role: str = "user"
) -> dict:
    
    username = username.strip()
    email = email.strip().lower()

    if not re.match(USERNAME_PATTERN, username):

        return {
            "success": False,
            "message": "Username must contain only letters, numbers and underscores (3–30 characters)."
        }
    try:
        email = validate_email(email).email
    except EmailNotValidError:

        return {
            "success":False,
            "message":"Invalid email."
        }

    if username_exists(username):

        return {
            "success": False,
            "message": "Username already exists."
        }
        
    if email_exists(email):

        return {
            "success": False,
            "message": "Email already exists."
        }
    
    if len(password) < 8:

        return {
            "success": False,
            "message": "Password must contain at least 8 characters."
        }
    
    hashed_password = hash_password(password)

    query = """
    INSERT INTO users
    (
        username,
        email,
        password_hash,
        role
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
                username,
                email,
                hashed_password,
                role
            )
        )

        return {
            "success": True,
            "message": "Registration successful."
        }

    except Exception:

        logger.exception("User registration failed.")

        return {
            "success": False,
            "message": "Registration failed. Please try again."
        }

# =====================================================
# AUTHENTICATE USER
# =====================================================

def authenticate_user(
    username: str,
    password: str
) -> dict:

    username = username.strip()
    if not re.match(USERNAME_PATTERN, username):

        return {
            "success": False,
            "message":"Invalid username."
        }

    query = """
    SELECT
        id,
        username,
        email,
        password_hash,
        role,
        is_active
    FROM users
    WHERE username = %s
    """

    try:
        user = fetch_one(query, (username,))
    except Exception:

        return {
            "success": False,
            "message": "Authentication service unavailable."
        }

    if not user:

        return {
                "success": False,
                "message": "Invalid username or password."
                }
        
    if not user["is_active"]:
        return {
            "success": False,
            "message": "Account is deactivated. Please contact the administrator."
        }

    if not verify_password(password, user["password_hash"]):

        return {
            "success": False,
            "message": "Invalid username or password."
            }

    try:
        log_login(user["id"])
    except Exception:
        logger.exception("Failed to log login history.")
    return {
        "success": True,
        "message": "Login successful.",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"]
        }
    }
# =====================================================
# GET USER PROFILE
# =====================================================

def get_user_profile(username: str) -> dict | None:

    query = """
    SELECT
        id,
        username,
        email,
        role,
        is_active,
        created_at
    FROM users
    WHERE username = %s
    """

    return fetch_one(
        query,
        (username,)
    )

# =====================================================
# LOG LOGIN HISTORY
# =====================================================

def log_login(
    user_id: int,
    ip_address: str = "Unknown"
):

    query = """
    INSERT INTO login_history
    (
        user_id,
        ip_address
    )
    VALUES
    (
        %s,
        %s
    )
    """

    execute_query(
        query,
        (
            user_id,
            ip_address
        )
    )

# =====================================================
# ADMIN CHECK
# =====================================================

def is_admin(username: str) -> bool:

    query = """
    SELECT role
    FROM users
    WHERE username = %s
    """

    user = fetch_one(
        query,
        (username,)
    )

    if not user:

        return False

    return user["role"] == "admin"

# =====================================================
# DEACTIVATE USER
# =====================================================

def deactivate_user(username: str) -> bool:

    query = """
    UPDATE users
    SET is_active = FALSE
    WHERE username = %s
    """

    try:

        execute_query(
            query,
            (username,)
        )

        return True

    except Exception as e:

        logger.exception("Failed to deactivate user.")

        return False

# =====================================================
# ACTIVATE USER
# =====================================================

def activate_user(username: str) -> bool:

    query = """
    UPDATE users
    SET is_active = TRUE
    WHERE username = %s
    """

    try:

        execute_query(
            query,
            (username,)
        )

        return True

    except Exception as e:

        logger.exception("Failed to activate user.")

        return False

# =====================================================
# GET ALL USERS (ADMIN)
# =====================================================

def get_all_users() -> list:

    query = """
    SELECT
        id,
        username,
        email,
        role,
        is_active,
        created_at
    FROM users
    ORDER BY created_at DESC
    """

    return fetch_all(query)