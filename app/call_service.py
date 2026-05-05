import os
import time
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

ELEVENLABS_OUTBOUND_URL = "https://api.elevenlabs.io/v1/convai/sip-trunk/outbound-call"
DEFAULT_CALL_REQUEST_TIMEOUT = float(os.getenv("CALL_REQUEST_TIMEOUT", "20"))
DEFAULT_CALL_REQUEST_RETRIES = int(os.getenv("CALL_REQUEST_RETRIES", "3"))
DEFAULT_CALL_REQUEST_RETRY_DELAY = float(os.getenv("CALL_REQUEST_RETRY_DELAY", "1"))


def _load_call_settings() -> dict[str, str | float | int | None]:
    load_dotenv(override=True)
    return {
        "api_key": os.getenv("ELEVENLABS_API_KEY"),
        "agent_id": os.getenv("ELEVENLABS_AGENT_ID"),
        "agent_phone_number_id": os.getenv("ELEVENLABS_AGENT_PHONE_NUMBER_ID"),
        "timeout": float(os.getenv("CALL_REQUEST_TIMEOUT", str(DEFAULT_CALL_REQUEST_TIMEOUT))),
        "retries": int(os.getenv("CALL_REQUEST_RETRIES", str(DEFAULT_CALL_REQUEST_RETRIES))),
        "retry_delay": float(
            os.getenv("CALL_REQUEST_RETRY_DELAY", str(DEFAULT_CALL_REQUEST_RETRY_DELAY))
        ),
    }


def _parse_response_data(response: httpx.Response) -> dict[str, Any]:
    try:
        data = response.json()
        if isinstance(data, dict):
            return data
        return {"raw_response": data}
    except ValueError:
        text = response.text.strip()
        return {"raw_response": text or "Empty response body"}

def request_call(
        phone_number:str,
        *,
        name:str | None = None,
        project_name:str | None = None,
        language: str | None = None,
        source: str = "telegram"
)->dict[str, Any]:
    settings = _load_call_settings()

    if not phone_number:
        return {
            "ok":False,
            "message":"Phone number is required"
        }

    missing_keys = [
        key
        for key, value in {
            "ELEVENLABS_API_KEY": settings["api_key"],
            "ELEVENLABS_AGENT_ID": settings["agent_id"],
            "ELEVENLABS_AGENT_PHONE_NUMBER_ID": settings["agent_phone_number_id"],
        }.items()
        if not value
    ]

    if missing_keys:
        return {
            "ok":False,
            "message":f"Missing environment variables {', '.join(missing_keys)}"
        }
    
    payload = {
        "agent_id":settings["agent_id"],
        "agent_phone_number_id":settings["agent_phone_number_id"],
        "to_number":phone_number
    }

    retries = max(1, int(settings["retries"]))
    retry_delay = max(0.0, float(settings["retry_delay"]))
    timeout = float(settings["timeout"])
    last_error: str | None = None

    try:
        with httpx.Client(timeout=timeout) as client:
            for attempt in range(1, retries + 1):
                try:
                    response = client.post(
                        ELEVENLABS_OUTBOUND_URL,
                        headers={
                            "Content-Type": "application/json",
                            "xi-api-key": str(settings["api_key"]),
                        },
                        json=payload,
                    )
                    data = _parse_response_data(response)

                    if response.status_code >= 400:
                        return {
                            "ok": False,
                            "message": data.get("message", "Call provider rejected the request"),
                            "status_code": response.status_code,
                            "provider_response": data,
                        }

                    return {
                        "ok": bool(data.get("success", False)),
                        "message": data.get("message", "Call request processed"),
                        "conversation_id": data.get("conversation_id"),
                        "sip_call_id": data.get("sip_call_id"),
                        "provider_response": data,
                        "request_meta": {
                            "phone_number": phone_number,
                            "name": name,
                            "project_name": project_name,
                            "language": language,
                            "source": source,
                        },
                        "attempts_used": attempt,
                    }

                except httpx.RequestError as exc:
                    last_error = str(exc)
                    if attempt >= retries:
                        break
                    time.sleep(retry_delay * attempt)

        return {
            "ok": False,
            "message": "Couldn't reach ElevenLabs after retries",
            "error": last_error,
            "attempts_used": retries,
        }

    except Exception as exc:
        return {
            "ok":False,
            "message":"Unexpected error while starting call",
            "error":str(exc),
        }



















