from app.tools.apartmentsByroomAndFloor import (
    get_available_apartments_by_floor_and_rooms,
)


def register_availability_by_floor_and_rooms_tools(mcp):
    @mcp.tool()
    def get_available_apartments_for_floor_and_rooms(floor: int, rooms: int) -> dict:
        """
        Gets available apartments by floor number and number of rooms.

        Args:
            floor: floor number
            rooms: number of rooms
        """
        result = get_available_apartments_by_floor_and_rooms(floor, rooms)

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
