# dramaapi (JavaScript)

JavaScript client for [DramaAPI](https://dramaapi.live): one REST API for 20+ short-drama platforms (DramaBox, ReelShort, ShortMax, GoodShort, DramaWave, MoboReels and more). Zero dependencies, Node 18+ or any browser with `fetch`, TypeScript types included.

```bash
npm install dramaapi
```

```js
import { DramaAPI, UnavailableError } from "dramaapi";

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
  if (e instanceof UnavailableError) console.log(e.message); // 503: not playable on the source
  else throw e;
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

Errors throw `DramaAPIError` with `.code`, as one of its subclasses: `AuthenticationError` (401/403: bad, expired or not yet activated key), `NotFoundError` (404), `QuotaExceededError` (429) or `UnavailableError` (503: not playable on the source). Network failures throw a plain `DramaAPIError` with code 0. Stream URLs are often signed for about an hour, so call `play()` again rather than storing them. Keep your key on the server side; do not ship it in browser code.

Free 7-day key: https://dramaapi.live/register or [@DramaAPIBot](https://t.me/DramaAPIBot) on Telegram · Full reference: https://dramaapi.live/docs

MIT licensed.
