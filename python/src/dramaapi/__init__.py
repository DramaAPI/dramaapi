"""Python client for DramaAPI, one REST API for 20+ short-drama platforms.

    from dramaapi import DramaAPI

    api = DramaAPI("YOUR_KEY")           # or set DRAMAAPI_KEY
    hit = api.search("billionaire", lang="en")["results"][0]
    print(api.play(hit["provider"], hit["id"], 1)["streamUrl"])

Docs: https://dramaapi.live/docs
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Iterator, Optional, Sequence, Union

__all__ = ["DramaAPI", "DramaAPIError", "AuthenticationError", "NotFoundError",
           "QuotaExceededError", "UnavailableError"]
__version__ = "0.2.0"

DEFAULT_BASE_URL = "https://dramaapi.live"


class DramaAPIError(Exception):
    """Raised for any non-successful response.

    `code` is the HTTP status the API returned (401 bad key, 404 unknown
    series, 429 quota used up, 503 episode not playable on the source, 0 for
    network errors). Catch a subclass below to handle one case only.
    """

    def __init__(self, code: int, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message


class AuthenticationError(DramaAPIError):
    """401/403: the key is missing, wrong, expired or not activated yet.

    Keys created through the Telegram bot (@DramaAPIBot) start inactive;
    activate them in your account or with the bot's /key command.
    """


class NotFoundError(DramaAPIError):
    """404: unknown provider, series or episode."""


class QuotaExceededError(DramaAPIError):
    """429: the daily quota is used up, or too many requests in a short time."""


class UnavailableError(DramaAPIError):
    """503: the episode is locked or removed on the source platform."""


_ERRORS = {401: AuthenticationError, 403: AuthenticationError, 404: NotFoundError,
           429: QuotaExceededError, 503: UnavailableError}


def _error(code: int, message: str) -> DramaAPIError:
    """The most specific error class for an HTTP status (all are DramaAPIError)."""
    return _ERRORS.get(code, DramaAPIError)(code, message)


class DramaAPI:
    """Thin, dependency-free client. Every method returns the parsed JSON."""

    def __init__(self, api_key: Optional[str] = None, *,
                 base_url: str = DEFAULT_BASE_URL, timeout: float = 30.0):
        self.api_key = api_key or os.environ.get("DRAMAAPI_KEY", "")
        if not self.api_key:
            raise ValueError("Pass api_key or set DRAMAAPI_KEY. "
                             "Free key: https://dramaapi.live/register")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ── endpoints ────────────────────────────────────────────────────────────

    def status(self) -> dict:
        """Providers with series and episode counts."""
        return self._get("/api/status")

    def providers(self) -> dict:
        """Provider slugs usable in the other methods."""
        return self._get("/api/providers")

    def search(self, keyword: str, *, provider: Union[str, Sequence[str], None] = None,
               lang: Optional[str] = None, page: int = 1, limit: int = 20) -> dict:
        """Search every provider at once, or only the given one(s).

        Each result carries its `provider` and `id`, ready for `play()`.
        """
        if isinstance(provider, (list, tuple, set)):
            provider = ",".join(provider)
        return self._get("/api/v1/search", keyword=keyword, provider=provider,
                         lang=lang, page=page, limit=limit)

    def home(self, provider: str, *, lang: Optional[str] = None,
             page: int = 1, limit: int = 20) -> dict:
        """Browse a provider's catalogue page by page."""
        return self._get(f"/{_seg(provider)}/api/v1/home",
                         lang=lang, page=page, limit=limit)

    def detail(self, provider: str, series_id: str) -> dict:
        """One series: title, cover, description, genres, episode count."""
        return self._get(f"/{_seg(provider)}/api/v1/detail/{_seg(series_id)}")

    def episodes(self, provider: str, series_id: str, *,
                 page: int = 1, limit: int = 100) -> dict:
        """One page of the episode list (`hasMore` tells if there is another)."""
        return self._get(f"/{_seg(provider)}/api/v1/episodes/{_seg(series_id)}",
                         page=page, limit=limit)

    def iter_episodes(self, provider: str, series_id: str,
                      *, limit: int = 500) -> Iterator[dict]:
        """Every episode of a series, fetching further pages as needed."""
        page = 1
        while True:
            data = self.episodes(provider, series_id, page=page, limit=limit)
            yield from data.get("episodes") or []
            if not data.get("hasMore"):
                return
            page += 1

    def play(self, provider: str, series_id: str, episode: int) -> dict:
        """`streamUrl`, `format` (HLS or MP4) and `subtitles` for one episode.

        Stream URLs are often signed for about an hour; call again instead of
        storing them.
        """
        return self._get(f"/{_seg(provider)}/api/v1/play/{_seg(series_id)}/{int(episode)}")

    # ── transport ────────────────────────────────────────────────────────────

    def _get(self, path: str, **params: Any) -> dict:
        query = {k: v for k, v in params.items() if v is not None}
        url = self.base_url + path + ("?" + urllib.parse.urlencode(query) if query else "")
        req = urllib.request.Request(url, headers={
            "X-API-Key": self.api_key,
            "Accept": "application/json",
            "User-Agent": f"dramaapi-python/{__version__}",
        })
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as ex:
            raise _error_from(ex) from None
        except urllib.error.URLError as ex:
            raise DramaAPIError(0, f"network error: {ex.reason}") from None
        if isinstance(data, dict) and data.get("status") is False:
            raise _error(int(data.get("code") or 0), str(data.get("error") or "error"))
        return data


def _seg(value: str) -> str:
    """Path segment: series IDs may contain characters that need escaping."""
    return urllib.parse.quote(str(value), safe="")


def _error_from(ex: urllib.error.HTTPError) -> DramaAPIError:
    try:
        body = json.loads(ex.read().decode("utf-8"))
        # FastAPI wraps HTTPException payloads in {"detail": …}
        if isinstance(body, dict) and isinstance(body.get("detail"), dict):
            body = body["detail"]
        msg = body.get("error") or body.get("detail") or ex.reason
    except Exception:
        msg = ex.reason
    return _error(ex.code, str(msg))
