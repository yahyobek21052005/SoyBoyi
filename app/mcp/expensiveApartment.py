from app.tools.expensive import get_expensive_apartment


def register_expensive_apartment_tools(mcp):
    @mcp.tool()
    def get_most_expensive_apartment() -> dict:
        """
        Gets the most expensive apartment.
        """
        result = get_expensive_apartment()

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
