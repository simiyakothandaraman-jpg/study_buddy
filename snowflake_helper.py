import snowflake.connector
import os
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

def store_chunks(filename, chunks):
    conn = get_connection()
    cursor = conn.cursor()
    for chunk in chunks:
        cursor.execute(
            "INSERT INTO chunks (filename, chunk_text) VALUES (%s, %s)",
            (filename, chunk)
        )
    conn.commit()
    cursor.close()
    conn.close()

def search_chunks(query, limit=5):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT chunk_text FROM chunks
        LIMIT %s
        """,
        (limit,)
    )
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return [r[0] for r in results]

def get_all_filenames():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT filename FROM chunks ORDER BY filename")
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return [r[0] for r in results]
