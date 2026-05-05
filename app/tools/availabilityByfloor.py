from smolagents import tool
from app.db import get_connection

@tool
def availability_by_floor(floor: int)->dict:
    """Gets apartments by floor number
     
      Args:
       floor: floor number """
    
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""SELECT project_name, floor_number, number_of_rooms, price, area FROM apartments WHERE floor_number = %s AND is_sold = FALSE """,(floor,))

        rows = cur.fetchall()

        return {
            "floor":floor,
            "apartments":[{
            "project_name": row[0],
            "floor_number": row[1],
            "number_of_rooms": row[2],
            "price": float(row[3]),
            "area":float(row[4]),
            } for row in rows]
        }
    finally:
        cur.close()
        conn.close()








