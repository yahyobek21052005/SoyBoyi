from smolagents import LiteLLMModel, ToolCallingAgent
from app.tools.apartmentByRooms import get_available_apartments_by_rooms
from app.tools.apartmentsByroomAndFloor import get_available_apartments_by_floor_and_rooms
from app.tools.availabilityByfloor import availability_by_floor
from app.tools.averagePriceByRooms import get_average_price_by_rooms
from app.tools.calc import calc_tool
from app.tools.cheapestAparments import get_cheapest_apartment
from app.tools.cheapestByfloor import get_cheapest_apartment_by_floor
from app.tools.cheapestByrooms import get_cheapest_apartment_by_rooms
from app.tools.expensive import get_expensive_apartment
from app.tools.expensiveByfloor import get_expensive_apartment_by_floor
from app.tools.expensiveByrooms import get_expensive_apartment_by_rooms
from app.tools.priceAverage import get_average_price
from app.tools.PriceByFloors import get_average_price_by_floor
from app.tools.web import web_search
from app.prompt import SYSTEM_PROMPT
from app.tools.retrieve_site_info import retrieve_site_info

model = LiteLLMModel(
    model_id = "openai/qwen3.6-35B-A3B",
    api_base="http://llm.ravshanjm.com/v1",
    api_key="EMPTY" 
)

chatBot = ToolCallingAgent(
    tools = [
    get_available_apartments_by_rooms,
    get_available_apartments_by_floor_and_rooms,
    availability_by_floor,
    get_average_price_by_rooms,
    calc_tool,
    get_cheapest_apartment,
    get_cheapest_apartment_by_floor,
    get_cheapest_apartment_by_rooms,
    get_expensive_apartment,
    get_expensive_apartment_by_floor,
    get_expensive_apartment_by_rooms,
    get_average_price,
    get_average_price_by_floor,
    web_search,
    retrieve_site_info,],
    instructions = SYSTEM_PROMPT,
    model = model,
    max_steps = 6,
)






















