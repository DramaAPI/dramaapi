// JavaScript client for DramaAPI, one REST API for 20+ short-drama platforms.
// Node 18+ or any browser with fetch. Docs: https://dramaapi.live/docs

export const VERSION = "0.2.0";
const DEFAULT_BASE_URL = "https://dramaapi.live";

/** Raised for any non-successful response; `code` is the HTTP status. */
export class DramaAPIError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = new.target.name;
    this.code = code;
  }
}

/** 401/403: the key is missing, wrong, expired or not activated yet (Telegram keys start inactive). */
export class AuthenticationError extends DramaAPIError {}
/** 404: unknown provider, series or episode. */
export class NotFoundError extends DramaAPIError {}
/** 429: the daily quota is used up, or too many requests in a short time. */
export class QuotaExceededError extends DramaAPIError {}
/** 503: the episode is locked or removed on the source platform. */
export class UnavailableError extends DramaAPIError {}

const ERRORS = { 401: AuthenticationError, 403: AuthenticationError, 404: NotFoundError,
                 429: QuotaExceededError, 503: UnavailableError };

/** The most specific error class for an HTTP status (all extend DramaAPIError). */
function apiError(code, message) {
  const E = ERRORS[code] || DramaAPIError;
  return new E(code, message);
}

const seg = (v) => encodeURIComponent(String(v));

export class DramaAPI {
  constructor(apiKey, { baseUrl = DEFAULT_BASE_URL, timeout = 30000, fetch: fetchImpl } = {}) {
    const envKey = typeof process !== "undefined" ? process.env?.DRAMAAPI_KEY : undefined;
    this.apiKey = apiKey || envKey || "";
    if (!this.apiKey) {
      throw new Error("Pass an API key or set DRAMAAPI_KEY. Free key: https://dramaapi.live/register");
    }
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.timeout = timeout;
    this._fetch = fetchImpl || globalThis.fetch.bind(globalThis);
  }

  status() { return this._get("/api/status"); }
  providers() { return this._get("/api/providers"); }

  /** Search every provider at once, or only `provider` (string or array). */
  search(keyword, { provider, lang, page = 1, limit = 20 } = {}) {
    if (Array.isArray(provider)) provider = provider.join(",");
    return this._get("/api/v1/search", { keyword, provider, lang, page, limit });
  }

  home(provider, { lang, page = 1, limit = 20 } = {}) {
    return this._get(`/${seg(provider)}/api/v1/home`, { lang, page, limit });
  }

  detail(provider, seriesId) {
    return this._get(`/${seg(provider)}/api/v1/detail/${seg(seriesId)}`);
  }

  episodes(provider, seriesId, { page = 1, limit = 100 } = {}) {
    return this._get(`/${seg(provider)}/api/v1/episodes/${seg(seriesId)}`, { page, limit });
  }

  /** Every episode of a series, fetching further pages as needed. */
  async *iterEpisodes(provider, seriesId, { limit = 500 } = {}) {
    for (let page = 1; ; page++) {
      const data = await this.episodes(provider, seriesId, { page, limit });
      yield* data.episodes || [];
      if (!data.hasMore) return;
    }
  }

  /** `streamUrl`, `format` (HLS or MP4) and `subtitles`. URLs are often signed for ~1h. */
  play(provider, seriesId, episode) {
    return this._get(`/${seg(provider)}/api/v1/play/${seg(seriesId)}/${Number.parseInt(episode, 10)}`);
  }

  async _get(path, params = {}) {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null) qs.set(k, String(v));
    const url = this.baseUrl + path + (qs.toString() ? `?${qs}` : "");
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), this.timeout);
    let res;
    try {
      res = await this._fetch(url, {
        headers: { "X-API-Key": this.apiKey, Accept: "application/json" },
        signal: ctrl.signal,
      });
    } catch (err) {
      throw new DramaAPIError(0, `network error: ${err.message}`);
    } finally {
      clearTimeout(timer);
    }
    let data;
    try { data = await res.json(); } catch { data = {}; }
    // FastAPI wraps HTTPException payloads in { detail: … }
    if (data && typeof data.detail === "object" && data.detail) data = data.detail;
    if (!res.ok || data?.status === false) {
      throw apiError(res.ok ? Number(data?.code || 0) : res.status,
                     String(data?.error || data?.detail || res.statusText || "error"));
    }
    return data;
  }
}

export default DramaAPI;
