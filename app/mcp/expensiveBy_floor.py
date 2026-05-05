from app.tools.expensiveByfloor import get_expensive_apartment_by_floor


def register_expensive_by_floor_tools(mcp):
    @mcp.tool()
    def get_most_expensive_apartment_for_floor(floor: int) -> dict:
        """
        Gets the most expensive apartment by floor number.

        Args:
            floor: floor number
        """
        result = get_expensive_apartment_by_floor(floor)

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
