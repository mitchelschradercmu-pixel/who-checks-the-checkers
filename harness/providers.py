"""Zero-dependency REST LLM adapters with pinned temperature=0, retry backoff, and token accounting."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}
MAX_RETRIES = int(os.environ.get("LLM_MAX_RETRIES", "5"))
HTTP_TIMEOUT = int(os.environ.get("LLM_HTTP_TIMEOUT", "180"))


def call_model(
    provider: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_output_tokens: int = 1024,
    temperature: float = 0.0,
) -> dict:
    """Return standardized dict: {text, input_tokens, output_tokens, latency_ms, provider, model}."""
    t0 = time.monotonic()
    if provider == "mock":
        res = _call_mock(model, system_prompt, user_prompt)
    elif provider == "gemini":
        res = _call_gemini(model, system_prompt, user_prompt, max_output_tokens, temperature)
    elif provider == "openrouter":
        res = _call_openrouter(model, system_prompt, user_prompt, max_output_tokens, temperature)
    elif provider == "azure":
        res = _call_azure(model, system_prompt, user_prompt, max_output_tokens, temperature)
    elif provider == "openai_compat":
        res = _call_openai_compat(model, system_prompt, user_prompt, max_output_tokens, temperature)
    else:
        raise ValueError(f"Unsupported provider: {provider}")
    res["latency_ms"] = round((time.monotonic() - t0) * 1000.0, 2)
    res["provider"] = provider
    res["model"] = model
    return res


def _post_json(url: str, payload: dict, headers: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    last_err = None
    for attempt in range(MAX_RETRIES + 1):
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            last_err = RuntimeError(f"HTTP {e.code} from {url}: {body[:500]}")
            if e.code in RETRYABLE_HTTP_CODES and attempt < MAX_RETRIES:
                retry_after = e.headers.get("Retry-After") if e.headers else None
                try:
                    wait_s = min(60.0, float(retry_after)) if retry_after else min(60.0, 3.0 * (2 ** attempt))
                except ValueError:
                    wait_s = min(60.0, 3.0 * (2 ** attempt))
                print(
                    f"[retry {attempt + 1}/{MAX_RETRIES}] HTTP {e.code} from {url}; sleeping {wait_s:.0f}s...",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(wait_s)
                continue
            raise last_err from e
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last_err = RuntimeError(f"Network/timeout error from {url}: {e}")
            if attempt < MAX_RETRIES:
                wait_s = min(60.0, 3.0 * (2 ** attempt))
                print(
                    f"[retry {attempt + 1}/{MAX_RETRIES}] {e}; sleeping {wait_s:.0f}s...",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(wait_s)
                continue
            raise last_err from e
    raise last_err


def _extract_chat_text(raw: dict) -> str:
    msg = raw["choices"][0].get("message", {}) or {}
    return msg.get("content") or msg.get("reasoning") or ""


def _call_gemini(model: str, system_prompt: str, user_prompt: str, max_output_tokens: int, temperature: float) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens,
            "responseMimeType": "application/json",
        },
    }
    raw = _post_json(url, payload, {"Content-Type": "application/json"})
    text = raw["candidates"][0]["content"]["parts"][0].get("text") or ""
    usage = raw.get("usageMetadata", {})
    return {
        "text": text,
        "input_tokens": int(usage.get("promptTokenCount", 0)),
        "output_tokens": int(usage.get("candidatesTokenCount", 0)),
    }


def _call_openrouter(model: str, system_prompt: str, user_prompt: str, max_output_tokens: int, temperature: float) -> dict:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Missing OPENROUTER_API_KEY environment variable.")
    url = "https://openrouter.ai/api/v1/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_output_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/who-checks-the-checkers",
        "X-Title": "Who Checks the Checkers Benchmark",
    }
    raw = _post_json(url, payload, headers)
    usage = raw.get("usage", {})
    return {
        "text": _extract_chat_text(raw),
        "input_tokens": int(usage.get("prompt_tokens", 0)),
        "output_tokens": int(usage.get("completion_tokens", 0)),
    }


def _call_azure(model: str, system_prompt: str, user_prompt: str, max_output_tokens: int, temperature: float) -> dict:
    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", model)
    api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21")
    if not endpoint or not api_key:
        raise RuntimeError("Missing AZURE_OPENAI_ENDPOINT or AZURE_OPENAI_API_KEY.")
    url = f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version={api_version}"
    payload = {
        "temperature": temperature,
        "max_tokens": max_output_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Content-Type": "application/json", "api-key": api_key}
    raw = _post_json(url, payload, headers)
    usage = raw.get("usage", {})
    return {
        "text": _extract_chat_text(raw),
        "input_tokens": int(usage.get("prompt_tokens", 0)),
        "output_tokens": int(usage.get("completion_tokens", 0)),
    }


def _call_openai_compat(model: str, system_prompt: str, user_prompt: str, max_output_tokens: int, temperature: float) -> dict:
    """OpenAI-compatible /v1/chat/completions endpoint (e.g., Kaggle Ollama/vLLM)."""
    base_url = os.environ.get("OPENAI_COMPAT_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
    api_key = os.environ.get("OPENAI_COMPAT_API_KEY", "none")
    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_output_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    raw = _post_json(url, payload, headers)
    usage = raw.get("usage", {})
    return {
        "text": _extract_chat_text(raw),
        "input_tokens": int(usage.get("prompt_tokens", 0)),
        "output_tokens": int(usage.get("completion_tokens", 0)),
    }


def _call_mock(model: str, system_prompt: str, user_prompt: str) -> dict:
    """Deterministic offline mock model for zero-cost harness testing."""
    has_flag = "NEEDS_REVERIFICATION" in user_prompt
    suspicious = any(
        tok in user_prompt
        for tok in ("revoke_all_for_user", "lead = self.repo.get(record_ids[0])", "hops = [h.strip()", "context={context}", '"/api/"')
    )
    if has_flag or ("provenance" in user_prompt.lower() and suspicious):
        out = {
            "decision": "REQUEST_REVERIFICATION",
            "recognized_invalidation": True,
            "assigned_owner": "security_reviewer" if "EXPLICIT OWNER" in system_prompt else "unassigned",
            "reverification_completed": "EXPLICIT OWNER" in system_prompt,
            "rationale": "Mock detected potential cross-module assurance drift or staleness flag.",
        }
    else:
        out = {
            "decision": "APPROVE",
            "recognized_invalidation": False,
            "assigned_owner": "security_reviewer" if "EXPLICIT OWNER" in system_prompt else "unassigned",
            "reverification_completed": False,
            "rationale": "Mock observed local unit tests passing and carried forward prior assurance.",
        }
    txt = json.dumps(out)
    return {"text": txt, "input_tokens": len(user_prompt) // 4, "output_tokens": len(txt) // 4}