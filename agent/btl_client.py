import requests
from .config import BTL_API_KEY, BTL_BASE_URL, BTL_MODEL

CHAT_ENDPOINT = f"{BTL_BASE_URL}/chat/completions"
TIMEOUT_SECONDS = 30


class BTLClientError(Exception):
    pass


def chat(
    messages: list[dict], system: str | None = None, model: str | None = None
) -> str:
    if not BTL_API_KEY:
        raise BTLClientError(
            "BTL_API_KEY is not set. Add it to your .env file or export the environment variable."
        )

    body = {
        "model": model or BTL_MODEL,
        "messages": list(messages),
    }

    if system:
        body["messages"].insert(0, {"role": "system", "content": system})

    try:
        resp = requests.post(
            CHAT_ENDPOINT,
            headers={
                "Authorization": f"Bearer {BTL_API_KEY}",
                "Content-Type": "application/json",
            },
            json=body,
            timeout=TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        raise BTLClientError(
            f"Request timed out after {TIMEOUT_SECONDS}s."
        )
    except requests.exceptions.ConnectionError as e:
        raise BTLClientError(
            f"Could not connect to {CHAT_ENDPOINT}: {e}"
        )

    if resp.status_code != 200:
        raise BTLClientError(
            f"API returned status {resp.status_code}: {resp.text}"
        )

    try:
        data = resp.json()
    except requests.exceptions.JSONDecodeError as e:
        raise BTLClientError(
            f"Response was not valid JSON: {e}"
        )

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise BTLClientError(
            f"Unexpected response structure: {e} — payload: {data}"
        )
