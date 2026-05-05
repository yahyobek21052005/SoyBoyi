from app.tools.PriceByFloors import get_average_price_by_floor


def register_average_price_by_floor_tools(mcp):
    @mcp.tool()
    def get_average_price_for_floor(floor: int) -> dict:
        """
        Gets average apartment price for a floor.

        Args:
            floor: floor number
        """
        result = get_average_price_by_floor(floor)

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
            "floor": result.get("floor"),
            "average_price": result.get("average_price"),
        }
