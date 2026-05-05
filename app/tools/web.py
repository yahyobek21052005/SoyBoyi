import requests
from bs4 import BeautifulSoup
from smolagents import tool


@tool
def web_search(query: str) -> str:
    """
    Search Murad Buildings official website via DuckDuckGo.

    Args:
        query: search query
    """
    query = f"site:mbc.uz {query}"
    url = f"https://duckduckgo.com/html/?q={query}"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
    except requests.RequestException:
        return "Couldn't get response"

    if response.status_code != 200:
        return "Error fetching search results"

    soup = BeautifulSoup(response.text, "html.parser")
    result = soup.find_all("a")

    if not result:
        return "No result found"

    output = []
    for r in result:
        text = r.get_text().strip()
        if text and len(text) > 40:
            output.append(text)
        if len(output) == 3:
            break

    if not output:
        return "No result found"

    return "\n".join(output)




























