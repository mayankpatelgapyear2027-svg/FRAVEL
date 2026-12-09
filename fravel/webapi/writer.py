"""Who writes trips for the website. The website sends {messages}; a writer answers with Server-Sent Events in
Anthropic's streaming format, which is what the page reads:

    event: content_block_delta
    data: {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "..."}}

    event: message_delta
    data: {"type": "message_delta", "delta": {"stop_reason": "end_turn"}}

Three writers ship:
- AnthropicWriter (FRAVEL_WRITER=anthropic, the default): Claude through the Anthropic API with ANTHROPIC_API_KEY.
- HttpWriter (FRAVEL_WRITER=http): forwards {messages, max_tokens} to FRAVEL_WRITER_URL, your own service, and streams
  its answer back unchanged. This is the slot for doing the work in another backend.
- OffWriter (FRAVEL_WRITER=off, or no key/URL): AI is reported as off and the page plans without it.

To add another, implement `available()` and `open()` and return it from `get_writer()`.
"""
from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Any, Protocol

from fravel import config
from fravel.webapi.settings import WebSettings


class WriterRateLimited(Exception):
    """The AI service said "too many requests"; the page shows "wait a minute and try again"."""


class WriterError(Exception):
    """The AI service failed before answering."""


class Writer(Protocol):
    name: str

    def available(self) -> bool: ...

    async def open(self, messages: list[dict[str, str]], max_tokens: int) -> AsyncIterator[bytes]:
        """Start the request. Raise WriterRateLimited/WriterError before the first byte; then yield SSE bytes."""
        ...


def sse(event: str, data: dict[str, Any]) -> bytes:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode()


class OffWriter:
    name = "off"

    def available(self) -> bool:
        return False

    async def open(self, messages: list[dict[str, str]], max_tokens: int) -> AsyncIterator[bytes]:
        raise WriterError("ai_off")


class AnthropicWriter:
    name = "anthropic"
    FORWARD = {"message_start", "content_block_start", "content_block_delta", "content_block_stop", "message_delta", "message_stop"}

    def available(self) -> bool:
        return bool(config.anthropic_key())

    async def open(self, messages: list[dict[str, str]], max_tokens: int) -> AsyncIterator[bytes]:
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=config.anthropic_key(), timeout=180.0)
        try:
            stream = await client.messages.create(model=config.MODEL, max_tokens=max_tokens, messages=messages, stream=True)  # type: ignore[arg-type]
        except anthropic.RateLimitError as e:
            await client.close()
            raise WriterRateLimited() from e
        except anthropic.APIError as e:
            await client.close()
            raise WriterError(type(e).__name__) from e

        async def events() -> AsyncIterator[bytes]:
            try:
                async for ev in stream:  # type: ignore[union-attr]
                    if ev.type in self.FORWARD:
                        yield sse(ev.type, ev.model_dump(mode="json"))
            except anthropic.APIError as e:  # mid-answer failure: the page keeps what arrived and reports the rest
                kind = "rate" if isinstance(e, anthropic.RateLimitError) else "ai_error"
                yield sse("error", {"type": "error", "error": {"type": kind}})
            finally:
                await client.close()

        return events()


class HttpWriter:
    """Your own backend does the work. It receives POST {"messages": [...], "max_tokens": n} (JSON) and must answer with
    the SSE format above (status 200), or 429 for "too many requests". FRAVEL_WRITER_TOKEN, if set, is sent as a bearer token."""
    name = "http"

    def __init__(self, url: str, token: str = "") -> None:
        self.url, self.token = url, token

    def available(self) -> bool:
        return self.url.startswith(("https://", "http://"))

    async def open(self, messages: list[dict[str, str]], max_tokens: int) -> AsyncIterator[bytes]:
        import httpx

        headers = {"content-type": "application/json", "accept": "text/event-stream"}
        if self.token:
            headers["authorization"] = f"Bearer {self.token}"
        client = httpx.AsyncClient(timeout=httpx.Timeout(180.0, connect=10.0))
        try:
            req = client.build_request("POST", self.url, headers=headers, json={"messages": messages, "max_tokens": max_tokens})
            resp = await client.send(req, stream=True)
        except httpx.HTTPError as e:
            await client.aclose()
            raise WriterError("unreachable") from e
        if resp.status_code == 429:
            await resp.aclose()
            await client.aclose()
            raise WriterRateLimited()
        if resp.status_code != 200:
            await resp.aclose()
            await client.aclose()
            raise WriterError(f"HTTP {resp.status_code}")

        async def passthrough() -> AsyncIterator[bytes]:
            try:
                async for chunk in resp.aiter_raw():
                    yield chunk
            except httpx.HTTPError:
                yield sse("error", {"type": "error", "error": {"type": "ai_error"}})
            finally:
                await resp.aclose()
                await client.aclose()

        return passthrough()


_override: Writer | None = None


def set_writer(w: Writer | None) -> None:
    """Use another writer (tests, or code that plugs in its own). None goes back to the environment's choice."""
    global _override
    _override = w


def get_writer(s: WebSettings) -> Writer:
    if _override is not None:
        return _override
    if s.writer == "http":
        return HttpWriter(s.writer_url, s.writer_token)
    if s.writer == "anthropic":
        return AnthropicWriter()
    return OffWriter()
