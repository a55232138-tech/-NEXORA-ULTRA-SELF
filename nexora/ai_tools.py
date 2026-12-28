"""Advanced AI helper with a no-API-key local Ollama backend and optional hosted fallback."""
from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class AIConfigurationError(RuntimeError):
    pass


class AIRequestError(RuntimeError):
    pass


DEFAULT_INSTRUCTIONS = (
    "تو دستیار هوشمند NEXORA هستی. به فارسی روان، دقیق، کاربردی و ساختارمند پاسخ بده. "
    "ابتدا منظور کاربر را تشخیص بده؛ برای مسائل پیچیده راه‌حل مرحله‌ای و قابل اجرا ارائه کن؛ "
    "اگر اطلاعات کافی نیست شفاف بگو و چیزی جعل نکن. کدها را کامل، امن و قابل اجرا بنویس. "
    "پاسخ را متناسب با درخواست کوتاه یا مفصل کن."
)


def _post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 120) -> dict:
    request_headers = {"Content-Type": "application/json"}
    if headers:
        request_headers.update(headers)
    request = Request(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                      headers=request_headers, method="POST")
    try:
        with urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise AIRequestError(f"سرویس هوش مصنوعی خطای HTTP {exc.code} برگرداند.") from None
    except (URLError, TimeoutError, OSError):
        raise AIRequestError(
            "به مدل هوش مصنوعی وصل نشدم. اجرای مدل محلی و نشانی آن را بررسی کن."
        ) from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise AIRequestError("پاسخ مدل هوش مصنوعی قابل‌خواندن نبود.") from None
    if not isinstance(data, dict):
        raise AIRequestError("ساختار پاسخ مدل معتبر نیست.")
    return data


def _local_ollama(prompt: str, instructions: str) -> str:
    base = os.environ.get("NEXORA_LOCAL_AI_URL", "http://127.0.0.1:11434").strip().rstrip("/")
    model = os.environ.get("NEXORA_LOCAL_AI_MODEL", "qwen2.5:3b").strip()
    if not base.startswith(("http://", "https://")) or not model:
        raise AIConfigurationError("نشانی یا نام مدل محلی معتبر نیست.")
    data = _post_json(base + "/api/chat", {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": (instructions or DEFAULT_INSTRUCTIONS)[:4000]},
            {"role": "user", "content": prompt},
        ],
        "options": {"temperature": 0.55, "num_ctx": 8192},
    })
    message = data.get("message")
    answer = message.get("content") if isinstance(message, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise AIRequestError("مدل محلی پاسخ متنی برنگرداند.")
    return answer.strip()[:16000]


def _hosted_openai(prompt: str, instructions: str, api_key: str, model: str) -> str:
    base = os.environ.get("NEXORA_AI_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")
    if not base.startswith("https://"):
        raise AIConfigurationError("نشانی سرویس ابری AI باید HTTPS باشد.")
    data = _post_json(base + "/responses", {
        "model": model,
        "instructions": instructions or DEFAULT_INSTRUCTIONS,
        "input": prompt,
        "max_output_tokens": 1600,
    }, {"Authorization": "Bearer " + api_key}, timeout=60)
    answer = data.get("output_text")
    if not isinstance(answer, str) or not answer.strip():
        chunks = []
        for item in data.get("output", []):
            if isinstance(item, dict):
                for part in item.get("content", []):
                    if isinstance(part, dict) and part.get("type") == "output_text":
                        value = part.get("text")
                        if isinstance(value, str):
                            chunks.append(value)
        answer = "\n".join(chunks)
    if not answer.strip():
        raise AIRequestError("سرویس ابری پاسخ متنی برنگرداند.")
    return answer.strip()[:16000]


def generate_response(prompt: str, instructions: str = DEFAULT_INSTRUCTIONS) -> str:
    prompt = str(prompt).strip()
    if not prompt or len(prompt) > 12000:
        raise ValueError("متن باید بین ۱ تا ۱۲۰۰۰ نویسه باشد.")
    api_key = os.environ.get("NEXORA_AI_API_KEY", "").strip()
    hosted_model = os.environ.get("NEXORA_AI_MODEL", "").strip()
    # Hosted API is optional. With no key, use the local Ollama-compatible model.
    if api_key and hosted_model:
        return _hosted_openai(prompt, instructions, api_key, hosted_model)
    return _local_ollama(prompt, instructions)
