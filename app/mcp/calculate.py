from app.tools.calc import calc_tool


def register_calculation_tools(mcp):
    @mcp.tool()
    def calculate_numbers(operation: str, numbers: list) -> dict:
        """
        Performs basic calculations.

        Args:
            operation: type of operation
            numbers: list of numbers to perform operation on
        """
        result = calc_tool(operation, numbers)

        if not isinstance(result, dict):
            return {
                "found": False,
                "message": "Unexpected format of response",
            }

        if result.get("error"):
            return {
                "found": False,
                "message": result["error"],
            }

        return {
            "found": True,
            "result": result.get("result"),
        }
