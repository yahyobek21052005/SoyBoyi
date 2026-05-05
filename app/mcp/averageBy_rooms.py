from app.tools.averagePriceByRooms import get_average_price_by_rooms


def register_average_price_by_rooms_tools(mcp):
    @mcp.tool()
    def get_average_price_for_rooms(rooms: int) -> dict:
        """
        Gets average price of apartments by rooms.

        Args:
            rooms: number of rooms
        """
        result = get_average_price_by_rooms(rooms)

        if not isinstance(result, dict):
            return {
                "found": False,
                "message": "Unexpected response format",
            }

        if result.get("error"):
            return {
                "found": False,
                "message": result["error"],
            }

        return {
            "found": True,
            "rooms": result.get("rooms"),
            "average_price": result.get("average_price"),
        }
