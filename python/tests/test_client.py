"""Offline tests: urlopen is replaced, no network or key needed."""
import io
import json
import sys
import unittest
import urllib.error
import urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dramaapi import (AuthenticationError, DramaAPI, DramaAPIError, NotFoundError,  # noqa: E402
                      QuotaExceededError, UnavailableError)


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _ok(payload):
    return _Resp(json.dumps(payload).encode())


def _http_error(code, payload):
    return urllib.error.HTTPError("u", code, "err", {}, io.BytesIO(json.dumps(payload).encode()))


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.api = DramaAPI("k123", base_url="https://example.test/")
        self.calls = []

    def _patch(self, *responses):
        it = iter(responses)

        def fake(req, timeout):
            self.calls.append(req)
            r = next(it)
            if isinstance(r, Exception):
                raise r
            return r
        return mock.patch("urllib.request.urlopen", side_effect=fake)

    def test_key_header_and_query(self):
        with self._patch(_ok({"status": True, "results": []})):
            self.api.search("love story", provider=["reelshort", "dramabox"], lang="en")
        req = self.calls[0]
        self.assertEqual(req.get_header("X-api-key"), "k123")
        u = urllib.parse.urlparse(req.full_url)
        self.assertEqual(u.path, "/api/v1/search")
        q = urllib.parse.parse_qs(u.query)
        self.assertEqual(q["keyword"], ["love story"])
        self.assertEqual(q["provider"], ["reelshort,dramabox"])
        self.assertEqual(q["lang"], ["en"])

    def test_none_params_dropped(self):
        with self._patch(_ok({"status": True, "results": []})):
            self.api.search("x")
        self.assertNotIn("lang=", self.calls[0].full_url)
        self.assertNotIn("provider=", self.calls[0].full_url)

    def test_series_id_escaped(self):
        with self._patch(_ok({"status": True, "streamUrl": "u", "format": "HLS"})):
            self.api.play("moboreels", "a/b c", 3)
        self.assertTrue(self.calls[0].full_url.endswith("/moboreels/api/v1/play/a%2Fb%20c/3"))

    def test_play_returns_stream_fields(self):
        with self._patch(_ok({"status": True, "streamUrl": "https://s/x.m3u8", "format": "HLS"})):
            out = self.api.play("reelshort", "rs-x", 1)
        self.assertEqual(out["streamUrl"], "https://s/x.m3u8")

    def test_flat_error_body(self):
        with self._patch(_http_error(503, {"status": False, "error": "No playable source", "code": 503})):
            with self.assertRaises(DramaAPIError) as cm:
                self.api.play("dramabox", "x", 1)
        self.assertEqual(cm.exception.code, 503)
        self.assertIn("No playable", cm.exception.message)

    def test_fastapi_detail_error_body(self):
        body = {"detail": {"status": False, "error": "Drama not found", "code": 404}}
        with self._patch(_http_error(404, body)):
            with self.assertRaises(DramaAPIError) as cm:
                self.api.detail("reelshort", "nope")
        self.assertEqual((cm.exception.code, cm.exception.message), (404, "Drama not found"))

    def test_status_false_with_200(self):
        with self._patch(_ok({"status": False, "error": "bad", "code": 400})):
            with self.assertRaises(DramaAPIError):
                self.api.status()

    def test_error_subclasses(self):
        cases = [(401, AuthenticationError), (403, AuthenticationError), (404, NotFoundError),
                 (429, QuotaExceededError), (503, UnavailableError), (500, DramaAPIError)]
        for code, cls in cases:
            with self.subTest(code=code):
                with self._patch(_http_error(code, {"status": False, "error": "e", "code": code})):
                    with self.assertRaises(cls) as cm:
                        self.api.status()
                self.assertIs(type(cm.exception), cls)
                self.assertIsInstance(cm.exception, DramaAPIError)

    def test_inactive_key_is_authentication_error(self):
        msg = "This API key is not activated yet. Activate it in your DramaAPI account."
        with self._patch(_http_error(401, {"status": False, "error": msg, "code": 401})):
            with self.assertRaises(AuthenticationError) as cm:
                self.api.search("x")
        self.assertIn("not activated", cm.exception.message)

    def test_iter_episodes_pages(self):
        p1 = _ok({"status": True, "episodes": [{"number": 1}, {"number": 2}], "hasMore": True})
        p2 = _ok({"status": True, "episodes": [{"number": 3}], "hasMore": False})
        with self._patch(p1, p2):
            nums = [e["number"] for e in self.api.iter_episodes("reelshort", "rs-x", limit=2)]
        self.assertEqual(nums, [1, 2, 3])
        self.assertIn("page=2", self.calls[1].full_url)

    def test_missing_key(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                DramaAPI()

    def test_env_key(self):
        with mock.patch.dict("os.environ", {"DRAMAAPI_KEY": "envk"}):
            self.assertEqual(DramaAPI().api_key, "envk")


if __name__ == "__main__":
    unittest.main()
