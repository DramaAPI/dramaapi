// DramaAPI example: search, list episodes, get a stream URL.
// Run: DRAMAAPI_KEY=your_key node dramaapi.mjs dramabox love
const BASE = 'https://dramaapi.live';
const KEY = process.env.DRAMAAPI_KEY;
if (!KEY) {
  console.error('Set DRAMAAPI_KEY. Get a free key at https://dramaapi.live/register or from @DramaAPIBot on Telegram.');
  process.exit(1);
}
const [provider = 'dramawave', keyword = 'love'] = process.argv.slice(2);

async function api(path) {
  const res = await fetch(BASE + path, { headers: { 'X-API-Key': KEY } });
  const data = await res.json();
  if (!data.status) throw new Error(`${data.code}: ${data.error}`);
  return data;
}

const search = await api(`/${provider}/api/v1/search?keyword=${encodeURIComponent(keyword)}`);
if (!search.results.length) {
  console.log('No series found.');
  process.exit(0);
}
const series = search.results[0];
console.log(`${series.title} (${series.totalEpisodes} episodes)`);

const { episodes } = await api(`/${provider}/api/v1/episodes/${encodeURIComponent(series.id)}`);
console.log(`Episodes listed: ${episodes.length}`);

const play = await api(`/${provider}/api/v1/play/${encodeURIComponent(series.id)}/1`);
console.log(`Episode 1 (${play.format}): ${play.streamUrl}`);
for (const s of play.subtitles ?? []) console.log(`  subtitles ${s.language}: ${s.url}`);
