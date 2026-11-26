# dramaapi (JavaScript)

JavaScript client for [DramaAPI](https://dramaapi.live): one REST API for 20+ short-drama platforms (DramaBox, ReelShort, ShortMax, GoodShort, DramaWave, MoboReels and more). Zero dependencies, Node 18+ or any browser with `fetch`, TypeScript types included.

> PyPI and npm releases are on the way. Until then, install straight from the
> [GitHub release](https://github.com/DramaAPI/dramaapi/releases/latest):

```bash
npm install https://github.com/DramaAPI/dramaapi/releases/download/v0.1.0/dramaapi-0.1.0.tgz
```

```js
import { DramaAPI, DramaAPIError } from "dramaapi";

const api = new DramaAPI("YOUR_KEY");   // or set DRAMAAPI_KEY

const { results } = await api.search("billionaire", { lang: "en" });
const hit = results[0];
console.log(hit.title, hit.provider, hit.totalEpisodes);

for await (const ep of api.iterEpisodes(hit.provider, hit.id)) {
  console.log(ep.number, ep.title);
}

try {
  const play = await api.play(hit.provider, hit.id, 1);
  console.log(play.format, play.streamUrl);
  for (const sub of play.subtitles ?? []) console.log(sub.language, sub.url);
} catch (e) {
  if (e instanceof DramaAPIError) console.log(e.code, e.message); // 503: not playable on the source
}
```

| Method | Endpoint |
|---|---|
| `status()` | `GET /api/status` |
| `providers()` | `GET /api/providers` |
| `search(keyword, { provider, lang, page, limit })` | `GET /api/v1/search` |
| `home(provider, { lang, page, limit })` | `GET /{provider}/api/v1/home` |
| `detail(provider, seriesId)` | `GET /{provider}/api/v1/detail/{id}` |
| `episodes(provider, seriesId, { page, limit })` | `GET /{provider}/api/v1/episodes/{id}` |
| `iterEpisodes(provider, seriesId)` | pages through every episode |
| `play(provider, seriesId, episode)` | `GET /{provider}/api/v1/play/{id}/{ep}` |

Errors throw `DramaAPIError` with `.code` (401 bad key, 404 unknown series, 429 quota used, 503 not playable). Stream URLs are often signed for about an hour, so call `play()` again rather than storing them. Keep your key on the server side; do not ship it in browser code.

Free 3-day key: https://dramaapi.live/register · Full reference: https://dramaapi.live/docs

MIT licensed.
