from app.tools.availabilityByfloor import availability_by_floor


def register_availability_by_floor_tools(mcp):
    @mcp.tool()
    def get_available_apartments_for_floor(floor: int) -> dict:
        """
        Gets available apartments by floor number.

        Args:
            floor: floor number
        """
        result = availability_by_floor(floor)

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
