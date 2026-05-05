from app.db import get_connection
from smolagents import tool

@tool
def get_available_apartments_by_rooms(rooms: int)->dict:
    """"Get available apartment count by number of rooms
    
    Args:
    rooms: number of rooms"""

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
                    SELECT project_name, floor_number, number_of_rooms, price, area  FROM apartments
                    WHERE number_of_rooms = %s AND is_sold = FALSE""",(rooms,))
        
        rows = cur.fetchall()

        return {
            "rooms":rooms,
            "apartments":[{
            "project_name": row[0],
            "floor_number": row[1],
            "number_of_rooms": row[2],
            "price": float(row[3]),
            "area": float(row[4]),
            } for row in rows]
        }
    finally:
        cur.close()
        conn.close()






 















    
