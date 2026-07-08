import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

required_env = [
    "MYSQL_HOST",
    "MYSQL_USER",
    "MYSQL_PASSWORD",
    "MYSQL_DATABASE"
]

missing = [
    var for var in required_env
    if not os.getenv(var)
]

if missing:
    raise RuntimeError(
        f"Missing environment variables: {', '.join(missing)}"
    )

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# =====================================================
# LOAD ENV VARIABLES
# =====================================================

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST"),
    "port": int(os.getenv("MYSQL_PORT", 3306)),
    "user": os.getenv("MYSQL_USER"),
    "password": os.getenv("MYSQL_PASSWORD"),
    "database": os.getenv("MYSQL_DATABASE"),
    "autocommit": False,
    "connection_timeout": 15,
}

# =====================================================
# CONNECTION POOL
# =====================================================

try:

    connection_pool = pooling.MySQLConnectionPool(
        pool_name="fraud_pool",
        pool_size=10,
        pool_reset_session=True,
        **MYSQL_CONFIG
    )

    logger.info("MySQL Connection Pool Created")

except Exception as e:

    logger.exception("Failed to create MySQL connection pool.")

    connection_pool = None

# =====================================================
# GET CONNECTION
# =====================================================

def get_connection():
    """
    Returns a MySQL connection from pool.
    """

    try:

        if connection_pool is None:
            raise Exception(
                "Connection pool not initialized."
            )

        conn = connection_pool.get_connection()

        if not conn.is_connected():
            conn.reconnect()

        return conn

    except Exception as e:

        logger.exception("Failed to obtain database connection.")

        raise RuntimeError(
            "Unable to connect to the database."
        ) from e

# =====================================================
# TEST CONNECTION
# =====================================================

def test_connection():

    try:

        conn = get_connection()

        cursor = conn.cursor(
                                buffered=True
                            )

        cursor.execute("SELECT DATABASE();")

        db_name = cursor.fetchone()

        logger.info(
    f"Connected to database: {db_name[0]}"
)

        cursor.close()
        conn.close()

        return True

    except Exception as e:
        logger.exception("Database connection test failed.")
        raise

# =====================================================
# EXECUTE INSERT / UPDATE / DELETE
# =====================================================

def execute_query(query, values=None):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        cursor = conn.cursor(
                                buffered=True
                            )

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        conn.commit()

        return cursor.lastrowid

    except Exception as e:

        if conn:
            conn.rollback()

        logger.exception(
                            "Database query execution failed."
                        )

        raise RuntimeError (
                                "Database query execution failed."
                            ) from e

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

# =====================================================
# FETCH ONE
# =====================================================

def fetch_one(query, values=None):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        cursor = conn.cursor(
                                dictionary=True,
                                buffered=True
                            )

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        return cursor.fetchone()

    except Exception as e:

        raise RuntimeError(
                            "Database fetch failed."
                        ) from e

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

# =====================================================
# FETCH ALL
# =====================================================

def fetch_all(query, values=None):

    conn = None
    cursor = None

    try:

        conn = get_connection()

        cursor = conn.cursor(dictionary=True,buffered=True)

        if values:
            cursor.execute(query, values)
        else:
            cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        logger.exception("Database fetch failed.")

        raise RuntimeError("Database fetch failed.") from e

    finally:

        if cursor:
            cursor.close()

        if conn:
            conn.close()

# =====================================================
# DATABASE HEALTH CHECK
# =====================================================

def health_check():

    try:

        conn = get_connection()

        cursor = conn.cursor(buffered=True)

        cursor.execute("SELECT 1")

        cursor.fetchone()

        cursor.close()
        conn.close()

        return {
    "status": "healthy",
    "database": MYSQL_CONFIG["database"],
    "host": MYSQL_CONFIG["host"]
}
    except Exception as e:

        logger.exception("Database health check failed.")

        return {"status": "unhealthy"}

#delete it before deploy
# =====================================================
# MAIN
# =====================================================

# if __name__ == "__main__":

#     print("Testing Database Connection...\n")

#     test_connection()

#     print(
#         health_check()
#     )