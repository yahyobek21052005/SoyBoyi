from smolagents import tool
from app.db import get_connection


@tool
def get_average_price_by_floor(floor: int) -> dict:
    """
    Get average apartment price by floor.

    Args:
        floor: floor number
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT AVG(price)
            FROM apartments
            WHERE floor_number = %s
        """, (floor,))
        result = cur.fetchone()[0]

        return {
            "floor": floor,
            "average_price": float(result) if result is not None else 0.0
        }
    finally:
        cur.close()
        conn.close()
