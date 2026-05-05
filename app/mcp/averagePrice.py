from app.tools.priceAverage import get_average_price


def register_average_price_tools(mcp):
    @mcp.tool()
    def get_average_apartment_price() -> dict:
        """
        Finds the average price of apartments.
        """
        result = get_average_price()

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
