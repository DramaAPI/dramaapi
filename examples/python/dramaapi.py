"""DramaAPI example: search, list episodes, get a stream URL.

Run: DRAMAAPI_KEY=your_key python dramaapi.py dramabox love
Needs: pip install requests
"""
import os
import sys
from urllib.parse import quote

import requests

BASE = "https://dramaapi.live"
KEY = os.environ.get("DRAMAAPI_KEY") or sys.exit(
    "Set DRAMAAPI_KEY. Get a free key at https://dramaapi.live/register or from @DramaAPIBot on Telegram.")


def api(path: str) -> dict:
    data = requests.get(BASE + path, headers={"X-API-Key": KEY}, timeout=30).json()
    if not data.get("status"):
        raise RuntimeError(f"{data.get('code')}: {data.get('error')}")
    return data


def main() -> None:
    provider = sys.argv[1] if len(sys.argv) > 1 else "dramawave"
    keyword = sys.argv[2] if len(sys.argv) > 2 else "love"

    results = api(f"/{provider}/api/v1/search?keyword={quote(keyword)}")["results"]
    if not results:
        print("No series found.")
        return
    series = results[0]
    print(f"{series['title']} ({series['totalEpisodes']} episodes)")

    episodes = api(f"/{provider}/api/v1/episodes/{quote(series['id'], safe='')}")["episodes"]
    print(f"Episodes listed: {len(episodes)}")

    play = api(f"/{provider}/api/v1/play/{quote(series['id'], safe='')}/1")
    print(f"Episode 1 ({play['format']}): {play['streamUrl']}")
    for sub in play.get("subtitles", []):
        print(f"  subtitles {sub['language']}: {sub['url']}")


if __name__ == "__main__":
    main()
