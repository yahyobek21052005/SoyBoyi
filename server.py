import html
import os
import threading
import time
from http import HTTPStatus

from mcp.server.fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse, Response

from app.call_service import request_call
from app.phone import normalize_number

from app.mcp.availByBoth import register_availability_by_floor_and_rooms_tools
from app.mcp.availByfloor import register_availability_by_floor_tools
from app.mcp.availByroom import register_availability_by_room_tools
from app.mcp.averageBy_rooms import register_average_price_by_rooms_tools
from app.mcp.averagePrice import register_average_price_tools
from app.mcp.calculate import register_calculation_tools
from app.mcp.cheapestApartment import register_cheapest_apartment_tools
from app.mcp.cheapestBy_floor import register_cheapest_by_floor_tools
from app.mcp.cheapestBy_rooms import register_cheapest_by_rooms_tools
from app.mcp.expensiveApartment import register_expensive_apartment_tools
from app.mcp.expensiveBy_floor import register_expensive_by_floor_tools
from app.mcp.expensiveBy_rooms import register_expensive_by_rooms_tools
from app.mcp.priceBy_floors import register_average_price_by_floor_tools
from app.mcp.retrieve_info import register_project_tools


mcp = FastMCP(
    name="Murad MCP",
    instructions="MCP server for Murad Buildings real estate project information.",
    stateless_http=True,
    json_response=True,
)

register_project_tools(mcp)
register_calculation_tools(mcp)
register_availability_by_floor_and_rooms_tools(mcp)
register_availability_by_floor_tools(mcp)
register_availability_by_room_tools(mcp)
register_average_price_by_rooms_tools(mcp)
register_average_price_tools(mcp)
register_cheapest_apartment_tools(mcp)
register_cheapest_by_floor_tools(mcp)
register_cheapest_by_rooms_tools(mcp)
register_expensive_apartment_tools(mcp)
register_expensive_by_floor_tools(mcp)
register_expensive_by_rooms_tools(mcp)
register_average_price_by_floor_tools(mcp)




@mcp.custom_route("/healthz", methods=["GET"], include_in_schema=False)
async def healthz(_: Request) -> Response:
    return PlainTextResponse("ok")


if __name__ == "__main__":
    mcp.run(transport="streamable-http")










