import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from validate_trial_links import check_url, restricted_routes


class ExactRestrictionTests(unittest.TestCase):
    def test_restricted_routes_are_never_requested_directly_or_through_redirects(self):
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                code = {"/redirect": 302, "/dead": 404}.get(self.path, 200)
                self.send_response(code)
                if code == 302:
                    self.send_header("Location", "/withheld")
                self.end_headers()

            def log_message(self, *_):
                pass

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            self.addCleanup(thread.join, 5)
            base = f"http://127.0.0.1:{server.server_port}"
            restrictions = restricted_routes({
                "entries": [
                    {"url": base + "/withheld/", "do_not_retry": True},
                    {"url": base + "/withheld/other", "do_not_retry": False},
                ]
            })
            try:
                self.assertEqual(check_url(base + "/withheld", restrictions)[0], "restricted")
                self.assertEqual(check_url(base + "/redirect", restrictions)[0], "restricted")
                self.assertEqual(check_url(base + "/withheld/other", restrictions)[0], "ok")
                self.assertEqual(check_url(base + "/dead", restrictions)[0], "dead")
                self.assertEqual(requests, ["/redirect", "/withheld/other", "/dead"])
            finally:
                server.shutdown()


if __name__ == "__main__":
    unittest.main()
