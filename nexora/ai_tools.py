"""Optional OpenAI Responses API client. Secrets are read only from environment."""
from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class AIConfigurationError(RuntimeError):
    pass


class AIRequestError(RuntimeError):
    pass


def generate_response(prompt: str, instructions: str = "به فارسی روشن، دقیق و مفید پاسخ بده.") -> str:
    prompt = str(prompt).strip()
    if not prompt or len(prompt) > 8000:
        raise ValueError("متن باید بین ۱ تا ۸۰۰۰ نویسه باشد.")
    api_key = os.environ.get("NEXORA_AI_API_KEY", "").strip()
    model = os.environ.get("NEXORA_AI_MODEL", "").strip()
    if not api_key or not model:
        raise AIConfigurationError(
            "برای فعال‌سازی هوش مصنوعی، متغیرهای NEXORA_AI_API_KEY و NEXORA_AI_MODEL را تنظیم کن."
        )
    base_url = os.environ.get("NEXORA_AI_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
    if not base_url.startswith("https://"):
        raise AIConfigurationError("نشانی سرویس AI باید HTTPS باشد.")
    payload = {
        "model": model,
        "instructions": str(instructions)[:2000],
        "input": prompt,
        "max_output_tokens": 1200,
    }
    request = Request(
        base_url + "/responses",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=45) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        # Never include response body, request headers, or key in user-visible errors.
        raise AIRequestError(f"سرویس AI خطای HTTP {exc.code} برگرداند.") from None
    except (URLError, TimeoutError, OSError):
        raise AIRequestError("ارتباط با سرویس AI برقرار نشد؛ اینترنت و نشانی API را بررسی کن.") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise AIRequestError("پاسخ سرویس AI قابل‌خواندن نبود.") from None

    if not isinstance(data, dict):
        raise AIRequestError("ساختار پاسخ سرویس AI معتبر نبود.")
    text = data.get("output_text")
    if not isinstance(text, str) or not text.strip():
        chunks = []
        for item in data.get("output", []):
            if not isinstance(item, dict):
                continue
            for part in item.get("content", []):
                if isinstance(part, dict) and part.get("type") == "output_text" and isinstance(part.get("text"), str):
                    chunks.append(part["text"])
        text = "\n".join(chunks)
    if not text.strip():
        raise AIRequestError("سرویس AI پاسخ متنی برنگرداند.")
    return text.strip()[:12000]
