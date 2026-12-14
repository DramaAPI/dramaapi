"""Builds the public OpenAPI specs from the live gateway spec.

    python3 openapi/build.py

- openapi/dramaapi.json : direct use (X-API-Key security scheme)
- openapi/rapidapi.json : RapidAPI import (no security scheme; RapidAPI handles
  auth and the gateway checks X-RapidAPI-Proxy-Secret)

The live spec also contains internal routes (/auth, /billing, /contact, ...);
only the 8 public endpoints are kept here. The provider list comes from /api/status.
"""
import copy
import json
import pathlib
import urllib.request

BASE = "https://dramaapi.live"
OUT = pathlib.Path(__file__).resolve().parent

PUBLIC = {
    "/api/status": ("Meta", "Service status",
                    "Every provider with its series and episode counts. Use it to discover provider slugs."),
    "/api/providers": ("Meta", "List providers",
                       "Provider slugs and display names accepted in the `{provider}` path segment."),
    "/api/v1/search": ("Search", "Search all providers",
                       "Search every provider at once. Each result carries its `provider` and `id`, ready for the play endpoint."),
    "/{provider}/api/v1/search": ("Search", "Search one provider",
                                  "Search a single provider's catalogue by title."),
    "/{provider}/api/v1/home": ("Catalogue", "Browse catalogue",
                                "Page through a provider's catalogue, optionally filtered by language."),
    "/{provider}/api/v1/detail/{series_id}": ("Catalogue", "Series details",
                                              "Title, cover, description, genres, language and episode count of one series."),
    "/{provider}/api/v1/episodes/{series_id}": ("Catalogue", "Episode list",
                                                "Episode numbers and titles. Use `page` and `hasMore` for long series."),
    "/{provider}/api/v1/play/{series_id}/{ep}": ("Playback", "Stream URL",
                                                 "`streamUrl` and `format` (HLS or MP4) for one episode, plus `subtitles` when available. "
                                                 "URLs are often signed for about an hour; request again instead of caching. "
                                                 "Returns 503 when the episode is locked or removed on the source."),
}

EXAMPLES = {
    "/api/v1/search": {"status": True, "keyword": "billionaire", "lang": "en", "page": 1, "hasMore": True,
                       "totalResults": 259, "results": [{
                           "id": "rs-billionaire-s-return", "title": "Billionaire's Return",
                           "description": "…", "thumbnail": "https://…/cover.jpg", "totalEpisodes": 69,
                           "language": "en", "provider": "reelshort", "genres": ["Revenge"], "tags": []}]},
    "/{provider}/api/v1/episodes/{series_id}": {"status": True, "provider": "reelshort",
                                                "dramaId": "rs-billionaire-s-return", "totalEpisodes": 69,
                                                "page": 1, "hasMore": False,
                                                "episodes": [{"number": 1, "season": 1, "title": "Episode 1", "locked": False}]},
    "/{provider}/api/v1/play/{series_id}/{ep}": {"status": True, "provider": "reelshort",
                                                 "dramaId": "rs-billionaire-s-return", "episode": 1,
                                                 "streamUrl": "https://…/playlist.m3u8", "format": "HLS",
                                                 "subtitles": [{"language": "en", "label": "English", "url": "https://…/en.vtt"}]},
}
EXAMPLES["/{provider}/api/v1/search"] = EXAMPLES["/api/v1/search"]

PARAM_EXAMPLES = {"keyword": "billionaire", "lang": "en", "series_id": "rs-billionaire-s-return", "ep": 1}


def fetch(path):
    # Cloudflare blocks the default Python-urllib User-Agent with a 403
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "dramaapi-openapi-build/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def build():
    live = fetch("/openapi.json")
    slugs = sorted(p["slug"] for p in fetch("/api/status")["providers"])
    n_series = sum(p.get("series") or 0 for p in fetch("/api/status")["providers"])

    paths = {}
    for path, (tag, summary, desc) in PUBLIC.items():
        op = copy.deepcopy(live["paths"][path]["get"])
        op["tags"], op["summary"], op["description"] = [tag], summary, desc
        op["operationId"] = summary.lower().replace(" ", "_")
        params = []
        for prm in op.get("parameters", []):
            if prm["name"] == "legacy":          # internal parameter
                continue
            if prm["name"] == "provider" and prm["in"] == "path":
                prm["schema"] = {"type": "string", "enum": slugs}
                prm["description"] = "Provider slug"
                prm["example"] = "reelshort"
            elif prm["name"] in PARAM_EXAMPLES:
                prm["example"] = PARAM_EXAMPLES[prm["name"]]
            params.append(prm)
        op["parameters"] = params
        ok = op.setdefault("responses", {}).setdefault("200", {"description": "OK"})
        if path in EXAMPLES:
            ok["content"] = {"application/json": {"schema": {"type": "object"}, "example": EXAMPLES[path]}}
        for code, text in (("401", "Missing, invalid, expired or not yet activated API key"), ("404", "Unknown provider or series"),
                           ("429", "Quota used up"), ("503", "Episode not playable on the source")):
            if code == "503" and "play" not in path:
                continue
            op["responses"].setdefault(code, {"description": text})
        op["responses"].pop("422", None)
        paths[path] = {"get": op}

    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "DramaAPI",
            "version": "1.0.0",
            "description": (f"One REST API for {len(slugs)} short-drama platforms (DramaBox, ReelShort, ShortMax, "
                            f"GoodShort, DramaWave, MoboReels and more): search {n_series:,} series, list episodes "
                            "and get playable HLS/MP4 stream URLs with subtitles. Every provider returns the same "
                            "JSON shape.\n\nDocs: https://dramaapi.live/docs"),
            "contact": {"name": "DramaAPI", "url": "https://dramaapi.live", "email": "hello@dramaapi.live"},
        },
        "externalDocs": {"description": "Full documentation", "url": "https://dramaapi.live/docs"},
        "servers": [{"url": BASE}],
        "tags": [{"name": t} for t in ("Search", "Catalogue", "Playback", "Meta")],
        "paths": paths,
        "components": {"schemas": live.get("components", {}).get("schemas", {})},
    }
    # 3.1 → 3.0: turn FastAPI's anyOf[...,null] into nullable (RapidAPI expects 3.0)
    def fix(o):
        if isinstance(o, dict):
            if "anyOf" in o and any(x == {"type": "null"} for x in o["anyOf"]):
                rest = [x for x in o["anyOf"] if x != {"type": "null"}]
                o.pop("anyOf")
                if len(rest) == 1:
                    o.update(rest[0])
                o["nullable"] = True
            for v in o.values():
                fix(v)
        elif isinstance(o, list):
            for v in o:
                fix(v)
    fix(spec)

    rapid = copy.deepcopy(spec)
    direct = copy.deepcopy(spec)
    direct["components"]["securitySchemes"] = {"ApiKey": {"type": "apiKey", "in": "header", "name": "X-API-Key"}}
    direct["security"] = [{"ApiKey": []}]
    direct["paths"]["/api/status"]["get"]["security"] = []

    (OUT / "dramaapi.json").write_text(json.dumps(direct, indent=2, ensure_ascii=False) + "\n")
    (OUT / "rapidapi.json").write_text(json.dumps(rapid, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(paths)} endpoints, {len(slugs)} providers → dramaapi.json, rapidapi.json")


if __name__ == "__main__":
    build()
