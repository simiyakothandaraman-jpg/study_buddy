import snowflake.connector
import os
import hashlib
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA")
    )

def setup_users_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id STRING DEFAULT UUID_STRING(),
            username STRING UNIQUE,
            password_hash STRING,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (username, hash_password(password))
        )
        conn.commit()
        cursor.close()
        conn.close()
        return True, "Account created successfully!"
    except Exception as e:
        if "already exists" in str(e) or "duplicate" in str(e).lower():
            return False, "Username already taken!"
        return False, f"Error: {e}"

def login_user(username, password):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT username FROM users WHERE username = %s AND password_hash = %s",
            (username, hash_password(password))
        )
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        if result:
            return True, "Login successful!"
        return False, "Invalid username or password!"
    except Exception as e:
        return False, f"Error: {e}"
