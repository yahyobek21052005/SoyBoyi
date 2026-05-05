from app.tools.cheapestByfloor import get_cheapest_apartment_by_floor


def register_cheapest_by_floor_tools(mcp):
    @mcp.tool()
    def get_cheapest_apartment_for_floor(floor: int) -> dict:
        """
        Gets the cheapest apartment by floor number.

        Args:
            floor: floor number
        """
        result = get_cheapest_apartment_by_floor(floor)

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
