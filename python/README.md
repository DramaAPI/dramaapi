# dramaapi (Python)

Python client for [DramaAPI](https://dramaapi.live): one REST API for 20+ short-drama platforms (DramaBox, ReelShort, ShortMax, GoodShort, DramaWave, MoboReels and more). No dependencies beyond the standard library.

```bash
pip install dramaapi
```

```python
from dramaapi import DramaAPI, UnavailableError

api = DramaAPI("YOUR_KEY")          # or set DRAMAAPI_KEY

hit = api.search("billionaire", lang="en")["results"][0]
print(hit["title"], hit["provider"], hit["totalEpisodes"])

for ep in api.iter_episodes(hit["provider"], hit["id"]):
    print(ep["number"], ep["title"])

try:
    play = api.play(hit["provider"], hit["id"], 1)
    print(play["format"], play["streamUrl"])
    for sub in play.get("subtitles", []):
        print(sub["language"], sub["url"])
except UnavailableError as e:
    print(e.message)                # 503: episode not playable on the source
```

| Method | Endpoint |
|---|---|
| `status()` | `GET /api/status` |
| `providers()` | `GET /api/providers` |
| `search(keyword, provider=None, lang=None, page=1, limit=20)` | `GET /api/v1/search` |
| `home(provider, lang=None, page=1, limit=20)` | `GET /{provider}/api/v1/home` |
| `detail(provider, series_id)` | `GET /{provider}/api/v1/detail/{id}` |
| `episodes(provider, series_id, page=1, limit=100)` | `GET /{provider}/api/v1/episodes/{id}` |
| `iter_episodes(provider, series_id)` | pages through every episode |
| `play(provider, series_id, episode)` | `GET /{provider}/api/v1/play/{id}/{ep}` |

Errors raise `DramaAPIError` with `.code` and `.message`, as one of its subclasses: `AuthenticationError` (401/403: bad, expired or not yet activated key), `NotFoundError` (404), `QuotaExceededError` (429) or `UnavailableError` (503: not playable on the source). Network failures raise a plain `DramaAPIError` with code 0. Stream URLs are often signed for about an hour, so call `play()` again rather than storing them.

Free 7-day key: https://dramaapi.live/register or [@DramaAPIBot](https://t.me/DramaAPIBot) on Telegram · Full reference: https://dramaapi.live/docs

MIT licensed.
