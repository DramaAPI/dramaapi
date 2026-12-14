# DramaAPI: Short Drama API

**One REST API for short-drama platforms:** DramaBox, ReelShort, ShortMax, GoodShort, DramaWave, MoboReels, NetShort, FlickReels, Playlet, FreeReels and more. Search series, list episodes and get playable stream URLs with subtitles, all with the same JSON shape on every provider.

**Website:** https://dramaapi.live · **Docs:** https://dramaapi.live/docs · **Free key:** https://dramaapi.live/register · **Telegram:** [@DramaAPIBot](https://t.me/DramaAPIBot)

> ### 🎬 New: [DramaFlix](https://dramaflix.tv) — a full streaming site *and Android app* built entirely on DramaAPI
> We shipped **[DramaFlix.tv](https://dramaflix.tv)**, a complete consumer streaming site powered end to end by this API — 150K+ short dramas from every provider, global search, HLS playback with subtitles, in 20+ languages, with free accounts and VIP. There's now a **native Android app** too, built on the same endpoints. It's a live, working proof that one DramaAPI key is enough to run a real product. See the [DramaFlix section](#dramaflix--a-full-streaming-site-on-one-api) below.

```bash
# search every platform at once, English catalogues only
curl -H "X-API-Key: YOUR_KEY" "https://dramaapi.live/api/v1/search?keyword=billionaire&lang=en"
```

## Features

- **22 providers** behind one interface. Switching platforms means changing one word in the path.
- **Search, series details, episode lists and stream URLs** (HLS or MP4) as JSON.
- **Subtitles** as WebVTT files per language where the provider has them (DramaWave up to 31 languages, WeTV, DramaNova, MoboReels).
- **Many languages:** English, Spanish, Portuguese, Indonesian, Thai, Korean, Japanese, Arabic, Turkish and more.
- **Free 7-day trial key** with 1,000 requests a day. Paid plans from $15 a month, up to 10M requests a day.

## DramaFlix — a full streaming site on one API

**[DramaFlix.tv](https://dramaflix.tv)** is our own consumer streaming site, built from the ground up on DramaAPI. Nothing is scraped or stored separately — every title, episode list and stream URL it shows comes straight from the endpoints documented here. It's both a showcase and the clearest answer to "what can I build with this?"

- **150K+ short dramas** from 22 providers in one catalogue, with global search across all of them.
- **In-browser playback:** HLS streaming with per-language WebVTT subtitles, continue-watching and episode progress.
- **20+ interface languages** with localised catalogues, categories and search.
- **Free viewer accounts and VIP**, responsive on phone, tablet and desktop.
- **Native Android app** (Kotlin + Jetpack Compose + Media3/ExoPlayer, not a WebView) wired to the same endpoints — HLS playback with subtitles, continue-watching, a Reels-style vertical player, 22 interface languages and in-app updates. Latest build **v1.6.0**, [download the APK](https://dramaflix.tv/app/dramaflix-26.apk).

If you're evaluating the API, [open DramaFlix](https://dramaflix.tv) — everything you see there, on the web or in the Android app, is a few `search` / `episodes` / `play` calls away in your own app.

## Telegram

DramaAPI also lives in Telegram, so you can get started without an email address:

- **[@DramaAPIBot](https://t.me/DramaAPIBot):** open the bot and tap **Open DramaAPI** to sign in with your Telegram account (no password, no email). The bot shows your key (`/key`), links to the docs (`/docs`) and sends payment receipts and key notices straight to the chat. It speaks the same 23 languages as the website.
- **[@DramaAPI_Support](https://t.me/DramaAPI_Support):** questions about the API, a provider or your plan? Message the team directly.

Keys created through Telegram start **inactive**, and the 7-day trial begins when you activate the key (with the button in your account or in the bot's `/key` reply). Until then, API calls return `401` with *"This API key is not activated yet."*

## Endpoints

All requests need your key in the `X-API-Key` header. Base URL: `https://dramaapi.live`.

| Method | Path | What it returns |
|---|---|---|
| GET | `/api/status` | Providers with series and episode counts (no key needed) |
| GET | `/{provider}/api/v1/home?lang=en&page=1` | Catalogue listing for a provider |
| GET | `/api/v1/search?keyword=love&lang=en` | Search **every provider at once**; each result says where it is |
| GET | `/{provider}/api/v1/search?keyword=love&lang=en` | Series matching a title in one provider |
| GET | `/{provider}/api/v1/detail/{seriesId}` | One series: title, cover, description, episode count |
| GET | `/{provider}/api/v1/episodes/{seriesId}` | Episode list |
| GET | `/{provider}/api/v1/play/{seriesId}/{episode}` | Stream URL, format and subtitles for one episode |

Example `play` response:

```json
{
  "status": true,
  "provider": "dramawave",
  "dramaId": "example-series",
  "episode": 1,
  "streamUrl": "https://.../index.m3u8",
  "format": "HLS",
  "subtitles": [
    { "language": "en", "label": "English", "url": "https://.../en.vtt" }
  ]
}
```

`language` is the catalogue a series was listed in. Dubbed versions carry their dub language; many non-English catalogues play the original video with local subtitles. Use `lang=en` to keep only English catalogues.

OpenAPI 3 spec: [openapi/dramaapi.json](openapi/dramaapi.json) (import into Postman, Insomnia or a code generator). Regenerate with `python3 openapi/build.py`.

Errors use the same shape on every endpoint: `{ "status": false, "error": "...", "code": 404 }`.

| Code | Meaning |
|---|---|
| `401` | Missing, invalid or expired key, or a Telegram key that is not activated yet |
| `404` | Unknown provider, series or episode |
| `429` | Daily quota used up (it resets 24 hours after your first request), or too many requests in a minute |
| `503` | The episode is locked or removed on the source platform; try another episode or provider |

## SDKs

Zero-dependency clients with the same methods in both languages: `search`, `home`, `detail`, `episodes`, `iterEpisodes`, `play`.

| Language | Install | Source |
|---|---|---|
| Python 3.8+ | `pip install dramaapi` · [PyPI](https://pypi.org/project/dramaapi/) | [python/](python/) |
| JavaScript / TypeScript (Node 18+, browser) | `npm install dramaapi` · [npm](https://www.npmjs.com/package/dramaapi) | [js/](js/) |

```bash
pip install dramaapi
npm install dramaapi
```

```python
from dramaapi import DramaAPI

api = DramaAPI("YOUR_KEY")
hit = api.search("billionaire", lang="en")["results"][0]
print(api.play(hit["provider"], hit["id"], 1)["streamUrl"])
```

```js
import { DramaAPI } from "dramaapi";

const api = new DramaAPI("YOUR_KEY");
const { results: [hit] } = await api.search("billionaire", { lang: "en" });
console.log((await api.play(hit.provider, hit.id, 1)).streamUrl);
```

From SDK 0.2.0, both SDKs raise a `DramaAPIError` (with `.code`) for any failed call, and a more specific subclass when you want to handle one case: `AuthenticationError` (401/403), `NotFoundError` (404), `QuotaExceededError` (429) and `UnavailableError` (503).

```python
from dramaapi import DramaAPI, QuotaExceededError, UnavailableError

try:
    stream = api.play("dramabox", series_id, 12)["streamUrl"]
except UnavailableError:
    stream = None          # locked on the source: skip this episode
except QuotaExceededError:
    raise SystemExit("Daily quota used up, upgrade at https://dramaapi.live/#pricing")
```

## Examples

| Language | File |
|---|---|
| JavaScript (Node 18+ or browser) | [examples/javascript/dramaapi.mjs](examples/javascript/dramaapi.mjs) |
| Python 3 | [examples/python/dramaapi.py](examples/python/dramaapi.py) |
| PHP | [examples/php/dramaapi.php](examples/php/dramaapi.php) |
| cURL | [examples/curl/dramaapi.sh](examples/curl/dramaapi.sh) |

Each example searches a provider, lists the episodes of the first result and prints the stream URL of episode 1.

## Guides

Step-by-step tutorials on the docs site:

- [Short Drama API Quickstart](https://dramaapi.live/guides/quickstart) — from a free key to your first stream URL with curl, Python and JS.
- [Using the Short Drama API in Python](https://dramaapi.live/guides/python) — SDK and plain `requests`, pagination, HLS/MP4 URLs, subtitles, error handling.
- [How to Get Short-Drama Stream URLs (HLS & MP4)](https://dramaapi.live/guides/stream-urls) — the `play` endpoint, player integration, expiring links, WebVTT subtitles.
- [Search Every Short-Drama Platform With One API Call](https://dramaapi.live/guides/search-all-providers) — the global search endpoint and when to scope to one provider.

All guides: https://dramaapi.live/guides

## Providers

| Provider | Slug | Series | Episodes |
|---|---|---:|---:|
| [ReelShort](https://dramaapi.live/providers/reelshort) | `reelshort` | 52,445 | 2,529,373 |
| [DramaBox](https://dramaapi.live/providers/dramabox) | `dramabox` | 25,133 | 1,562,376 |
| [MoboReels](https://dramaapi.live/providers/moboreels) | `moboreels` | 23,414 | 1,145,040 |
| [NetShort](https://dramaapi.live/providers/netshort2) | `netshort2` | 15,839 | 717,744 |
| [Vigloo](https://dramaapi.live/providers/vigloo) | `vigloo` | 8,659 | 33,268 |
| [ShortMax](https://dramaapi.live/providers/shortmax) | `shortmax` | 8,199 | 394,702 |
| [GoodShort](https://dramaapi.live/providers/goodshort) | `goodshort` | 6,663 | 370,622 |
| [HappyShort](https://dramaapi.live/providers/happyshort) | `happyshort` | 4,472 | 323,553 |
| [JoyReels](https://dramaapi.live/providers/joyreels) | `joyreels` | 3,053 | 160,560 |
| [KalosTV](https://dramaapi.live/providers/kalostv) | `kalostv` | 1,718 | 108,228 |
| [BonusTV](https://dramaapi.live/providers/bonustv) | `bonustv` | 1,656 | 79 |
| [DramaWave](https://dramaapi.live/providers/dramawave) | `dramawave` | 793 | 39,171 |
| [FlickReels](https://dramaapi.live/providers/flickreels) | `flickreels` | 712 | 31,823 |
| [FreeReels](https://dramaapi.live/providers/freereels) | `freereels` | 647 | 32,905 |
| [RaptDrama](https://dramaapi.live/providers/raptdrama) | `raptdrama` | 379 | 17,405 |
| [PineDrama](https://dramaapi.live/providers/pinadrama) | `pinadrama` | 363 | 19,667 |
| [DramaNova](https://dramaapi.live/providers/dramanova) | `dramanova` | 255 | 13,331 |
| [FlexTV](https://dramaapi.live/providers/flextv) | `flextv` | 148 | 8,690 |
| [WeTV](https://dramaapi.live/providers/wetv) | `wetv` | 78 | 1,645 |
| [Velolo](https://dramaapi.live/providers/velolo) | `velolo` | 64 | 4,784 |
| [Playlet](https://dramaapi.live/providers/playlet) | `playlet` | 23 | 1,177 |
| [ReelBuzz](https://dramaapi.live/providers/reelbuzz) | `reelbuzz` | 19 | 1,516 |

154,732 series and 7,517,659 episodes in total. Live counts: https://dramaapi.live/api/status

## Pricing

| Plan | Price | Requests |
|---|---|---|
| Trial | Free for 7 days | 1,000 / day |
| Starter | $15 / month | 200,000 / day |
| Pro | $50 / month | 1,000,000 / day |
| Business | $99 / month | 10,000,000 / day |

Paid with USDT (TRC-20), TRX or LTC. Details: https://dramaapi.live/#pricing

## License

The example code in this repository is MIT licensed. DramaAPI is an independent service and is not affiliated with the platforms it indexes.
