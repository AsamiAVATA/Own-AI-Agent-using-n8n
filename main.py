import json

try:
    import requests  # type: ignore[import-not-found]
except ModuleNotFoundError:
    requests = None

from config import N8N_WEBHOOK_URL


def _extract_text(value):
    if value is None:
        return ""

    if isinstance(value, str):
        return value.strip()

    if isinstance(value, list):
        parts = []
        for item in value:
            text = _extract_text(item)
            if text:
                parts.append(text)
        return "\n".join(parts)

    if isinstance(value, dict):
        preferred_keys = [
            "response",
            "output",
            "message",
            "text",
            "content",
            "answer",
            "reply",
        ]

        for key in preferred_keys:
            if key in value:
                extracted = _extract_text(value[key])
                if extracted:
                    return extracted

        if len(value) == 1:
            for nested_value in value.values():
                extracted = _extract_text(nested_value)
                if extracted:
                    return extracted

        flattened = []
        for key, item in value.items():
            if key in {"status", "code", "type"}:
                continue
            extracted = _extract_text(item)
            if extracted:
                flattened.append(f"{key}: {extracted}")

        if flattened:
            return "\n".join(flattened)

        return json.dumps(value, ensure_ascii=False)

    return str(value)


def send_message(message):
    if requests is None:
        return "Error: The 'requests' package is not installed."

    if not N8N_WEBHOOK_URL:
        return "Error: N8N_WEBHOOK_URL is not configured."

    payload = {
        "message": message
    }

    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        if not response.text.strip():
            return "The workflow returned an empty response."

        try:
            data = response.json()
            extracted = _extract_text(data)
            if extracted:
                return extracted
            return response.text

        except ValueError:
            return response.text

    except requests.exceptions.Timeout:
        return "Error: n8n took too long to respond."

    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to n8n."

    except requests.exceptions.HTTPError as exc:
        return f"Webhook HTTP error: {exc}"

    except requests.exceptions.RequestException as exc:
        return f"Request failed: {exc}"