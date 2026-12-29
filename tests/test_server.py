from __future__ import annotations

import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("INTERNET_ARCHIVE_MCP_INTERNAL", "1")

import server as s
from server import (
    AccessRestricted,
    ArchiveUnavailable,
    InternetArchiveClient,
    ItemNotFound,
    build_search_query,
    clean_fts_text,
    normalize_identifier,
    normalize_item,
    normalize_search_doc,
    normalize_url,
    resolve_sort,
    strip_html,
)


class _FakeResponse:
    def __init__(self, payload=None, *, text: str = "", content: bytes | None = None,
                 status_code: int = 200, content_type: str = "application/json", encoding: str = "utf-8"):
        self._payload = payload
        self.text = text
        self.content = content if content is not None else text.encode("utf-8")
        self.status_code = status_code
        self.headers = {"content-type": content_type}
        self.encoding = encoding

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


class UtilityTests(unittest.TestCase):
    def test_strip_html_compacts_markup(self) -> None:
        html = "<div><p>Hello <b>world</b></p><script>ignore()</script><p>Next</p></div>"
        self.assertEqual(strip_html(html), "Hello world\n\nNext")

    def test_clean_fts_text_removes_highlight_tags(self) -> None:
        self.assertEqual(clean_fts_text("<IA_FTS_MATCH>ALICE</IA_FTS_MATCH> IN WONDERLAND"), "ALICE IN WONDERLAND")

    def test_normalize_identifier_accepts_details_url(self) -> None:
        self.assertEqual(normalize_identifier("https://archive.org/details/aliceinwonderlan00carriala"),
                         "aliceinwonderlan00carriala")
        self.assertEqual(normalize_identifier("https://archive.org/download/abc/file.txt"), "abc")

    def test_normalize_identifier_rejects_garbage(self) -> None:
        for bad in ("", "   ", "has space", "a/b/c"):
            with self.assertRaises(ValueError):
                normalize_identifier(bad)

    def test_normalize_url_adds_scheme_and_keeps_wildcards(self) -> None:
        self.assertEqual(normalize_url("example.com"), "https://example.com")
        self.assertEqual(normalize_url("example.com/*"), "example.com/*")
        self.assertEqual(normalize_url("https://example.com/a"), "https://example.com/a")

    def test_resolve_sort_aliases_and_raw(self) -> None:
        self.assertEqual(resolve_sort("downloads"), "downloads desc")
        self.assertEqual(resolve_sort("newest"), "publicdate desc")
        self.assertIsNone(resolve_sort("relevance"))
        self.assertEqual(resolve_sort("date desc"), "date desc")
        with self.assertRaises(ValueError):
            resolve_sort("sideways")

    def test_build_search_query_combines_filters(self) -> None:
        q = build_search_query(
            query="alice in wonderland", mediatype="Texts", collection="gutenberg",
            creator="Lewis Carroll", year_from=1900, year_to=1930, language="eng",
        )
        self.assertEqual(
            q,
            'alice in wonderland AND mediatype:texts AND collection:gutenberg AND creator:"Lewis Carroll" '
            "AND year:[1900 TO 1930] AND language:eng",
        )

    def test_build_search_query_open_ended_year(self) -> None:
        self.assertEqual(build_search_query(year_from=2000), "year:[2000 TO *]")

    def test_normalize_search_doc_drops_missing_fields(self) -> None:
        doc = {
            "identifier": "x1", "title": ["First", "Second"], "mediatype": "texts",
            "creator": ["A", "B"], "downloads": "1234", "item_size": 42,
            "collection": ["gutenberg", "fav-x"], "year": "1921",
        }
        out = normalize_search_doc(doc)
        self.assertEqual(out["identifier"], "x1")
        self.assertEqual(out["title"], "First")
        self.assertEqual(out["creator"], "A; B")
        self.assertEqual(out["downloads"], 1234)
        self.assertEqual(out["collections"], ["gutenberg", "fav-x"])
        self.assertEqual(out["year"], 1921)
        self.assertNotIn("license", out)
        self.assertNotIn("language", out)
        self.assertEqual(out["url"], "https://archive.org/details/x1")

    def test_normalize_item(self) -> None:
        payload = {
            "metadata": {
                "identifier": "id1", "title": "A Book", "mediatype": "texts",
                "creator": ["Carroll, Lewis", "Dodgson"],
                "description": ["<p>First line.</p><p>Second line.</p>"],
                "collection": ["gutenberg", "cdl"],
                "subject": ["fantasy", "children"],
                "access-restricted-item": "true",
            },
            "files": [
                {"name": "id1_djvu.txt", "format": "DjVuTXT", "size": "100", "sha1": "aa"},
                {"name": "id1.pdf", "format": "Text PDF", "size": "900", "sha1": "bb"},
            ],
            "item_size": "1000",
        }
        out = normalize_item("id1", payload)
        self.assertEqual(out["identifier"], "id1")
        self.assertEqual(out["title"], "A Book")
        self.assertEqual(out["creator"], "Carroll, Lewis; Dodgson")
        self.assertEqual(out["description"], "First line.\n\nSecond line.")
        self.assertEqual(out["text_file"], "id1_djvu.txt")
        self.assertEqual(out["files_count"], 2)
        self.assertTrue(out["access_restricted"])
        self.assertIn("note", out)
        self.assertNotIn("files", out)

        with_files = normalize_item("id1", payload, include_files=True, file_limit=1)
        self.assertEqual(len(with_files["files"]), 1)
        self.assertEqual(with_files["files"][0]["sha1"], "aa")
        self.assertIn("files_note", with_files)


class ClientBehaviorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = InternetArchiveClient()

    def test_search_items_parses_response(self) -> None:
        payload = {"response": {"numFound": "25", "docs": [{"identifier": "a", "title": "A"}]}}
        with patch.object(self.client, "_get_json", return_value=payload) as mocked:
            out = self.client.search_items(query="cats", mediatype="texts", limit=5, page=2)
        self.assertEqual(out["total"], 25)
        self.assertEqual(out["returned"], 1)
        self.assertTrue(out["has_more"])
        self.assertEqual(out["results"][0]["identifier"], "a")
        sent_params = mocked.call_args.kwargs["params"]
        self.assertIn(("q", "cats AND mediatype:texts"), sent_params)
        self.assertIn(("page", "2"), sent_params)
        self.assertIn(("sort[]", "downloads desc"), sent_params)

    def test_search_items_rejects_unknown_mediatype(self) -> None:
        with self.assertRaises(ValueError):
            self.client.search_items(query="x", mediatype="holograms")

    def test_get_item_missing_raises(self) -> None:
        with patch.object(self.client, "_get_json", return_value={}), self.assertRaises(ItemNotFound):
            self.client.get_item("missing")

    def test_get_item_text_pages(self) -> None:
        metadata = {
            "metadata": {"identifier": "id1"},
            "files": [{"name": "id1_djvu.txt", "format": "DjVuTXT"}],
        }
        fake = _FakeResponse(text="0123456789" * 120, content_type="text/plain")

        def fake_get_json(url, **kwargs):
            return metadata

        with patch.object(self.client, "_get_json", side_effect=fake_get_json), \
             patch.object(self.client, "_request", return_value=fake):
            first = self.client.get_item_text("id1", offset=0, max_chars=500)
            second = self.client.get_item_text("id1", offset=first["next_offset"], max_chars=500)
            past_end = self.client.get_item_text("id1", offset=99999, max_chars=500)
        self.assertEqual(first["total_chars"], 1200)
        self.assertEqual(first["returned_chars"], 500)
        self.assertTrue(first["truncated"])
        self.assertEqual(first["next_offset"], 500)
        self.assertEqual(second["returned_chars"], 500)
        self.assertEqual(len(second["text"]), 500)
        self.assertEqual(past_end["returned_chars"], 0)
        self.assertIn("note", past_end)

    def test_get_item_text_no_text_file(self) -> None:
        metadata = {"metadata": {"identifier": "vid"}, "files": [{"name": "vid.mp4", "format": "MPEG4"}]}
        with patch.object(self.client, "_get_json", return_value=metadata), self.assertRaises(ValueError):
            self.client.get_item_text("vid")

    def test_search_inside_cleans_matches(self) -> None:
        metadata = {"metadata": {"identifier": "id1"}, "server": "ia601.us.archive.org", "dir": "/1/items/id1"}
        inside = {
            "indexed": True,
            "matches": [
                {"text": "<IA_FTS_MATCH>ALICE</IA_FTS_MATCH> IN WONDERLAND", "par": [{"page": 5}]},
                {"text": "second hit", "par": [{"page": 9}]},
            ],
        }

        def fake_get_json(url, **kwargs):
            if "metadata" in url:
                return metadata
            return inside

        with patch.object(self.client, "_get_json", side_effect=fake_get_json):
            out = self.client.search_inside("id1", "alice", limit=1)
        self.assertTrue(out["indexed"])
        self.assertEqual(out["total_matches"], 2)
        self.assertEqual(len(out["matches"]), 1)
        self.assertEqual(out["matches"][0], {"text": "ALICE IN WONDERLAND", "page": 5})

    def test_search_inside_empty_adds_hint(self) -> None:
        metadata = {"metadata": {"identifier": "id1"}, "server": "s", "dir": "/1"}
        with patch.object(self.client, "_get_json", side_effect=[metadata, {"indexed": True, "matches": []}]):
            out = self.client.search_inside("id1", "zzz")
        self.assertEqual(out["matches"], [])
        self.assertIn("hint", out)

    def test_wayback_history_parses_cdx(self) -> None:
        cdx = json.dumps([
            ["timestamp", "original", "statuscode", "mimetype", "digest", "length"],
            ["20020120142510", "http://example.com:80/", "200", "text/html", "D1", "1792"],
            ["20020328012821", "http://www.example.com:80/", "200", "text/html", "D2", "481"],
        ])
        fake = _FakeResponse(text=cdx, content_type="application/json")
        with patch.object(self.client, "_request", return_value=fake):
            out = self.client.wayback_history("example.com", limit=1)
        self.assertEqual(out["count"], 1)
        self.assertTrue(out["has_more"])
        self.assertEqual(out["snapshots"][0]["date"], "2002-01-20T14:25:10Z")
        self.assertIn("https://web.archive.org/web/20020120142510/", out["snapshots"][0]["snapshot_url"])

    def test_wayback_snapshot_falls_back_to_cdx_when_availability_fails(self) -> None:
        cdx = json.dumps([
            ["timestamp", "original", "statuscode", "mimetype"],
            ["20021129054348", "http://example.com/", "200", "text/html"],
        ])
        html = "<html><body><h1>Hello</h1><p>archived page</p></body></html>"

        def fake_request(url, params=None, timeout=None):
            if "cdx" in url:
                return _FakeResponse(text=cdx, content_type="application/json")
            return _FakeResponse(text=html, content_type="text/html")

        def fake_get_json(url, params=None, timeout=None):
            raise ArchiveUnavailable("HTTP 503")

        with patch.object(self.client, "_get_json", side_effect=fake_get_json), \
             patch.object(self.client, "_request", side_effect=fake_request):
            out = self.client.wayback_snapshot("example.com", timestamp="2002")
        self.assertEqual(out["timestamp"], "20021129054348")
        self.assertIn("Hello", out["text"])
        self.assertIn("archived page", out["text"])
        self.assertFalse(out["truncated"])

    def test_wayback_snapshot_binary_has_no_text(self) -> None:
        fake = _FakeResponse(text="", content=b"%PDF-1.4", content_type="application/pdf")
        with patch.object(self.client, "_resolve_snapshot", return_value=("20100101000000", "http://example.com/a.pdf")), \
             patch.object(self.client, "_request", return_value=fake):
            out = self.client.wayback_snapshot("http://example.com/a.pdf")
        self.assertEqual(out["text"], "")
        self.assertIn("note", out)

    def test_request_403_is_access_restricted(self) -> None:
        fake = _FakeResponse(status_code=403)
        with patch.object(s.requests, "get", return_value=fake), self.assertRaises(AccessRestricted):
            self.client._request("https://archive.org/download/x/file.txt")

    def test_request_retries_once_on_500(self) -> None:
        responses = [_FakeResponse(status_code=503), _FakeResponse(text="ok", content_type="text/plain")]
        with patch.object(s.requests, "get", side_effect=responses) as mocked:
            resp = self.client._request("https://archive.org/x")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(mocked.call_count, 2)


class CacheAndBackoffTests(unittest.TestCase):
    def test_get_json_caches_repeated_calls(self) -> None:
        client = InternetArchiveClient(cache_ttl_seconds=60)
        resp = _FakeResponse(payload={"metadata": {"identifier": "id1"}, "files": []})
        with patch.object(client, "_request", return_value=resp) as req:
            client.get_item("id1")
            client.get_item("id1")
        self.assertEqual(req.call_count, 1)

    def test_cache_entry_expires(self) -> None:
        client = InternetArchiveClient(cache_ttl_seconds=0.05)
        resp = _FakeResponse(payload={"metadata": {"identifier": "id1"}, "files": []})
        with patch.object(client, "_request", return_value=resp) as req:
            client.get_item("id1")
            time.sleep(0.08)
            client.get_item("id1")
        self.assertEqual(req.call_count, 2)

    def test_request_retry_backs_off(self) -> None:
        client = InternetArchiveClient()
        responses = [_FakeResponse(status_code=503), _FakeResponse(text="ok", content_type="text/plain")]
        with patch.object(s.requests, "get", side_effect=responses), patch.object(s.time, "sleep") as slept:
            resp = client._request("https://archive.org/x")
        self.assertEqual(resp.status_code, 200)
        slept.assert_called_once()
        self.assertLessEqual(slept.call_args.args[0], 2.0)

    def test_wayback_availability(self) -> None:
        client = InternetArchiveClient()
        payload = {"archived_snapshots": {"closest": {
            "available": True, "timestamp": "20060101064348",
            "url": "http://web.archive.org/web/20060101064348/http://www.example.com:80/",
        }}}
        with patch.object(client, "_get_json", return_value=payload):
            out = client.wayback_availability("example.com")
        self.assertTrue(out["available"])
        self.assertEqual(out["timestamp"], "20060101064348")
        self.assertIn("20060101064348id_", out["raw_snapshot_url"])

    def test_wayback_availability_falls_back_to_cdx(self) -> None:
        client = InternetArchiveClient()
        with patch.object(client, "_get_json", side_effect=ArchiveUnavailable("HTTP 503")), \
             patch.object(client, "_resolve_snapshot", return_value=("20021129054348", "http://example.com/")):
            out = client.wayback_availability("example.com")
        self.assertTrue(out["available"])
        self.assertEqual(out["timestamp"], "20021129054348")

    def test_wayback_availability_not_found(self) -> None:
        client = InternetArchiveClient()
        payload = {"archived_snapshots": {}}
        with patch.object(client, "_get_json", return_value=payload), \
             patch.object(client, "_resolve_snapshot", side_effect=ItemNotFound("nope")):
            out = client.wayback_availability("never-archived.example")
        self.assertFalse(out["available"])

    def test_wayback_availability_tool_adds_hint_when_missing(self) -> None:
        with patch.object(s.client, "wayback_availability", return_value={"url": "x", "available": False}):
            out = json.loads(s.wayback_availability("https://example.com"))
        self.assertFalse(out["available"])
        self.assertIn("hint", out)


class TransportTests(unittest.TestCase):
    def test_default_is_stdio(self) -> None:
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("INTERNET_ARCHIVE_MCP_TRANSPORT", None)
            self.assertEqual(s._transport_settings([])["transport"], "stdio")

    def test_cli_streamable_http(self) -> None:
        got = s._transport_settings(["--transport", "streamable-http", "--host", "0.0.0.0", "--port", "9123"])
        self.assertEqual(got, {"transport": "streamable-http", "host": "0.0.0.0", "port": 9123, "path": "/mcp"})

    def test_env_streamable_http(self) -> None:
        with patch.dict(os.environ, {"INTERNET_ARCHIVE_MCP_TRANSPORT": "http", "INTERNET_ARCHIVE_MCP_PORT": "8765"}):
            got = s._transport_settings([])
        self.assertEqual(got["transport"], "streamable-http")
        self.assertEqual(got["port"], 8765)


class ToolContractTests(unittest.TestCase):
    def test_search_items_tool_returns_json_on_bad_mediatype(self) -> None:
        out = json.loads(s.search_items(query="x", mediatype="nope"))
        self.assertIn("error", out)
        self.assertIn("[INPUT_FIXABLE]", out["error"])

    def test_get_item_tool_maps_not_found_to_brief(self) -> None:
        with patch.object(s.client, "get_item", side_effect=ItemNotFound("missing")):
            out = json.loads(s.get_item("missing"))
        self.assertIn("Item not found", out["error"])
        self.assertIn("search_items", out["error"])

    def test_get_item_text_tool_maps_restricted(self) -> None:
        with patch.object(s.client, "get_item_text", side_effect=AccessRestricted("HTTP 403")):
            out = json.loads(s.get_item_text("somebook"))
        self.assertIn("Access restricted", out["error"])

    def test_get_item_text_tool_maps_value_error_to_no_text_brief(self) -> None:
        with patch.object(s.client, "get_item_text", side_effect=ValueError("no text file")):
            out = json.loads(s.get_item_text("vid"))
        self.assertIn("No readable plain text", out["error"])

    def test_wayback_history_empty_returns_no_snapshot_brief(self) -> None:
        with patch.object(s.client, "wayback_history", return_value={"url": "x", "count": 0, "snapshots": []}):
            out = json.loads(s.wayback_history("https://example.com"))
        self.assertIn("No Wayback Machine capture found", out["error"])

    def test_count_rows_understands_result_shapes(self) -> None:
        self.assertEqual(s._count_rows(json.dumps({"results": [1, 2]})), 2)
        self.assertEqual(s._count_rows(json.dumps({"matches": [1]})), 1)
        self.assertEqual(s._count_rows(json.dumps({"snapshots": []})), 0)
        self.assertEqual(s._count_rows(json.dumps({"text": "hello"})), 1)
        self.assertEqual(s._count_rows(json.dumps({"text": ""})), 0)
        self.assertEqual(s._count_rows(json.dumps({"error": "x"})), 0)


if __name__ == "__main__":
    unittest.main()
