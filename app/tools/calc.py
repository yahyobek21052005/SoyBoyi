from smolagents import tool

@tool
def calc_tool(operation:str, numbers:list)->dict:
    """
    perform basic calculations

    Args:
    operation: type of operation(sum, average)
    numbers: list of number to work with 
    """

    if not numbers:
        return {"error":"Numbers not provided"}
    if operation == "sum":
        return {"result":sum(numbers)}
    elif operation == "average":
        return {"result":sum(numbers)/len(numbers)}
    else:
        return {"error":"Invalid operation"}
    








    