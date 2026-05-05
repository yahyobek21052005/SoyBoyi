from smolagents import tool
from app.db import get_connection


@tool
def get_expensive_apartment_by_rooms(rooms: int) -> dict:
    """
    Get the expensive apartment by number of rooms.

    Args:
        rooms: number of rooms
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT project_name, floor_number, number_of_rooms, price, area
            FROM apartments
            WHERE number_of_rooms = %s
            ORDER BY price DESC
            LIMIT 1
        """, (rooms,))
        row = cur.fetchone()

        if not row:
            return {"error": "No apartments found"}

        return {
            "project_name": row[0],
            "floor_number": row[1],
            "number_of_rooms": row[2],
            "price": float(row[3]),
            "area": float(row[4]),
        }
    finally:
        cur.close()
        conn.close()
