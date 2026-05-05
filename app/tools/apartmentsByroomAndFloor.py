from smolagents import tool
from app.db import get_connection


@tool
def get_available_apartments_by_floor_and_rooms(floor: int, rooms: int) -> dict:
    """
    Get available apartments by floor and number of rooms.

    Args:
        floor: floor number
        rooms: number of rooms
    """
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT project_name, floor_number, number_of_rooms, price, area
            FROM apartments
            WHERE floor_number = %s
              AND number_of_rooms = %s
              AND is_sold = FALSE
        """, (floor, rooms))

        rows = cur.fetchall()

        return {
            "floor": floor,
            "rooms": rooms,
            "available_count": len(rows),
            "apartments": [
                {
                    "project_name": row[0],
                    "floor_number": row[1],
                    "number_of_rooms": row[2],
                    "price": float(row[3]),
                    "area": float(row[4]),
                }
                for row in rows
            ]
        }
    finally:
        cur.close()
        conn.close()
