// Offline tests: fetch is injected, no network or key needed.
import { test } from "node:test";
import assert from "node:assert/strict";
import { DramaAPI, DramaAPIError, AuthenticationError, NotFoundError,
         QuotaExceededError, UnavailableError } from "../index.js";

function fakeFetch(...responses) {
  const calls = [];
  const fn = async (url, init) => {
    calls.push({ url, init });
    const [status, body] = responses.shift();
    return { ok: status >= 200 && status < 300, status, statusText: "x", json: async () => body };
  };
  fn.calls = calls;
  return fn;
}

test("key header and query params", async () => {
  const f = fakeFetch([200, { status: true, results: [] }]);
  const api = new DramaAPI("k123", { baseUrl: "https://example.test/", fetch: f });
  await api.search("love story", { provider: ["reelshort", "dramabox"], lang: "en" });
  const u = new URL(f.calls[0].url);
  assert.equal(f.calls[0].init.headers["X-API-Key"], "k123");
  assert.equal(u.pathname, "/api/v1/search");
  assert.equal(u.searchParams.get("keyword"), "love story");
  assert.equal(u.searchParams.get("provider"), "reelshort,dramabox");
  assert.equal(u.searchParams.get("lang"), "en");
});

test("undefined params dropped", async () => {
  const f = fakeFetch([200, { status: true, results: [] }]);
  await new DramaAPI("k", { fetch: f }).search("x");
  assert.ok(!f.calls[0].url.includes("lang="));
  assert.ok(!f.calls[0].url.includes("provider="));
});

test("series id escaped", async () => {
  const f = fakeFetch([200, { status: true, streamUrl: "u", format: "HLS" }]);
  await new DramaAPI("k", { fetch: f }).play("moboreels", "a/b c", 3);
  assert.ok(f.calls[0].url.endsWith("/moboreels/api/v1/play/a%2Fb%20c/3"));
});

test("flat error body", async () => {
  const f = fakeFetch([503, { status: false, error: "No playable source", code: 503 }]);
  await assert.rejects(new DramaAPI("k", { fetch: f }).play("dramabox", "x", 1),
    (e) => e instanceof DramaAPIError && e.code === 503 && /No playable/.test(e.message));
});

test("fastapi detail error body", async () => {
  const f = fakeFetch([404, { detail: { status: false, error: "Drama not found", code: 404 } }]);
  await assert.rejects(new DramaAPI("k", { fetch: f }).detail("reelshort", "nope"),
    (e) => e.code === 404 && /Drama not found/.test(e.message));
});

test("error subclasses by status", async () => {
  const cases = [[401, AuthenticationError], [403, AuthenticationError], [404, NotFoundError],
                 [429, QuotaExceededError], [503, UnavailableError], [500, DramaAPIError]];
  for (const [code, E] of cases) {
    const f = fakeFetch([code, { status: false, error: "e", code }]);
    await assert.rejects(new DramaAPI("k", { fetch: f }).status(),
      (e) => e.constructor === E && e instanceof DramaAPIError && e.name === E.name && e.code === code);
  }
});

test("inactive key is an AuthenticationError", async () => {
  const f = fakeFetch([401, { status: false, error: "This API key is not activated yet.", code: 401 }]);
  await assert.rejects(new DramaAPI("k", { fetch: f }).search("x"),
    (e) => e instanceof AuthenticationError && /not activated/.test(e.message));
});

test("iterEpisodes pages", async () => {
  const f = fakeFetch(
    [200, { status: true, episodes: [{ number: 1 }, { number: 2 }], hasMore: true }],
    [200, { status: true, episodes: [{ number: 3 }], hasMore: false }],
  );
  const nums = [];
  for await (const e of new DramaAPI("k", { fetch: f }).iterEpisodes("reelshort", "rs-x", { limit: 2 })) nums.push(e.number);
  assert.deepEqual(nums, [1, 2, 3]);
  assert.ok(f.calls[1].url.includes("page=2"));
});

test("missing key throws", () => {
  const saved = process.env.DRAMAAPI_KEY;
  delete process.env.DRAMAAPI_KEY;
  try { assert.throws(() => new DramaAPI()); } finally { if (saved) process.env.DRAMAAPI_KEY = saved; }
});
