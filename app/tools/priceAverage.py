from smolagents import tool
from app.db import get_connection


@tool
def get_average_price() -> dict:
    """
    Get overall average apartment price.
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT AVG(price)
            FROM apartments
        """)
        result = cur.fetchone()[0]

        return {
            "average_price": float(result) if result is not None else 0.0
        }
    finally:
        cur.close()
        conn.close()
