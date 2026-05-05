from app.tools.apartmentByRooms import get_available_apartments_by_rooms


def register_availability_by_room_tools(mcp):
    @mcp.tool()
    def get_available_apartments_for_rooms(rooms: int) -> dict:
        """
        Gets available apartments by number of rooms.

        Args:
            rooms: number of rooms
        """
        result = get_available_apartments_by_rooms(rooms)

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
            "result": result,
        }
