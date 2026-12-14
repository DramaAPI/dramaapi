# Changelog

## 0.2.0 (2026-12-14)

SDKs (Python and JavaScript):

- Errors now come as subclasses of `DramaAPIError`, so one case can be handled on its own:
  `AuthenticationError` (401/403), `NotFoundError` (404), `QuotaExceededError` (429) and
  `UnavailableError` (503). Existing `except DramaAPIError` / `instanceof DramaAPIError`
  code keeps working unchanged.
- In JavaScript, `error.name` is the subclass name.

API and docs:

- Sign in with Telegram through [@DramaAPIBot](https://t.me/DramaAPIBot); support at
  [@DramaAPI_Support](https://t.me/DramaAPI_Support).
- Keys created through Telegram start inactive; until activated, calls return `401`
  ("This API key is not activated yet."). The 7-day trial starts at activation.
- OpenAPI specs regenerated: 22 providers (adds `freereels` and `playlet`), English-only
  descriptions, and the 401 response now documents inactive keys.
- CI also runs on Python 3.14 and Node 24.

## 0.1.0

- First release of the Python and JavaScript SDKs: `search`, `home`, `detail`, `episodes`,
  `iter_episodes` / `iterEpisodes` and `play`.
