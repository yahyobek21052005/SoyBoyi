from smolagents import tool
from app.db import get_connection


@tool
def get_average_price_by_rooms(rooms: int) -> dict:
    """
    Get average apartment price by number of rooms.

    Args:
        rooms: number of rooms
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT AVG(price)
            FROM apartments
            WHERE number_of_rooms = %s
        """, (rooms,))
        result = cur.fetchone()[0]

        return {
            "rooms": rooms,
            "average_price": float(result) if result is not None else 0.0
        }
    finally:
        cur.close()
        conn.close()




