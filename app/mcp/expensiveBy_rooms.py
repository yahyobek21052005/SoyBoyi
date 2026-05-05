from app.tools.expensiveByrooms import get_expensive_apartment_by_rooms


def register_expensive_by_rooms_tools(mcp):
    @mcp.tool()
    def get_most_expensive_apartment_for_rooms(rooms: int) -> dict:
        """
        Gets the most expensive apartment by number of rooms.

        Args:
            rooms: number of rooms
        """
        result = get_expensive_apartment_by_rooms(rooms)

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
