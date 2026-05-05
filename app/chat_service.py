from app.agent import chatBot

def clean_response(response):
    if hasattr(response, "to_raw"):
        response = response.to_raw()

    if isinstance(response, list):
        text_parts = []
        for item in response:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        response = "\n".join(text_parts).strip()

    if not isinstance(response, str):
        response = str(response)

    blocked_markers = [
        "Calling tools:",
        "Observation:",
        "Tool call:",
        "tool_calls",
    ]

    for marker in blocked_markers:
        if marker in response:
            response = response.split(marker)[0].strip()

    if not response:
        return "Sorry, I couldn't format the answer correctly."

    return response


def chat(message:str)->str:
    try:
        response = chatBot.run(message)
        return clean_response(response)
    except Exception:
        return "Sorry, I couldn't process your request right now. Please try again."










