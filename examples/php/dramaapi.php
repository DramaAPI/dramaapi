<?php
// DramaAPI example: search, list episodes, get a stream URL.
// Run: DRAMAAPI_KEY=your_key php dramaapi.php dramabox love

const BASE = 'https://dramaapi.live';

if (!getenv('DRAMAAPI_KEY')) {
    fwrite(STDERR, "Set DRAMAAPI_KEY. Get a free key at https://dramaapi.live/register or from @DramaAPIBot on Telegram.\n");
    exit(1);
}

function api(string $path): array {
    $ctx = stream_context_create(['http' => [
        'header' => 'X-API-Key: ' . getenv('DRAMAAPI_KEY'),
        'ignore_errors' => true,
        'timeout' => 30,
    ]]);
    $data = json_decode(file_get_contents(BASE . $path, false, $ctx), true);
    if (empty($data['status'])) {
        throw new RuntimeException(($data['code'] ?? '?') . ': ' . ($data['error'] ?? 'request failed'));
    }
    return $data;
}

$provider = $argv[1] ?? 'dramawave';
$keyword  = $argv[2] ?? 'love';

$results = api("/$provider/api/v1/search?keyword=" . urlencode($keyword))['results'];
if (!$results) {
    exit("No series found.\n");
}
$series = $results[0];
echo "{$series['title']} ({$series['totalEpisodes']} episodes)\n";

$id = rawurlencode($series['id']);
$episodes = api("/$provider/api/v1/episodes/$id")['episodes'];
echo 'Episodes listed: ' . count($episodes) . "\n";

$play = api("/$provider/api/v1/play/$id/1");
echo "Episode 1 ({$play['format']}): {$play['streamUrl']}\n";
foreach ($play['subtitles'] ?? [] as $sub) {
    echo "  subtitles {$sub['language']}: {$sub['url']}\n";
}
