from app.tools.cheapestAparments import get_cheapest_apartment


def register_cheapest_apartment_tools(mcp):
    @mcp.tool()
    def get_cheapest_available_apartment() -> dict:
        """
        Gets the cheapest apartment.
        """
        result = get_cheapest_apartment()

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
