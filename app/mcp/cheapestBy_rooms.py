from app.tools.cheapestByrooms import get_cheapest_apartment_by_rooms


def register_cheapest_by_rooms_tools(mcp):
    @mcp.tool()
    def get_cheapest_apartment_for_rooms(rooms: int) -> dict:
        """
        Gets the cheapest apartment by rooms.

        Args:
            rooms: number of rooms
        """
        result = get_cheapest_apartment_by_rooms(rooms)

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
