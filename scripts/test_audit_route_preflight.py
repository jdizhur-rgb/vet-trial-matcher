import unittest
from hashlib import sha256

from audit_route_preflight import captured_response, decide, detect_access_barrier


class RoutePreflight(unittest.TestCase):
    def test_exact_denial_is_shared_across_direct_request_methods(self):
        url = "https://www.hospital.example/clinical/study-A/?page_id=12"
        restriction = {"url": url, "do_not_retry": True,
                       "observed_at": "2026-12-01T00:00:00Z", "origin": "saved-proof.json"}
        variants = [
            "https://hospital.example/clinical/study-A?page_id=12&ref=gallery#cohort",
            "https://www.hospital.example/clinical/study-A/?utm_source=search&page_id=12",
            "https://www.hospital.example/clinical/study-A/?page_id=13",
            "https://www.hospital.example/clinical/study-B/?page_id=12",
            "https://www.hospital.example/clinical/study-A/?page_id=12&ref=actual-protocol-id",
            "https://www.hospital.example/clinical/Study-A/?page_id=12",
        ]
        rows = decide(variants, [restriction])
        self.assertEqual([row["decision"] for row in rows],
                         ["do_not_request"] * 2 + ["no_saved_exact_restriction"] * 4)
        self.assertEqual(rows[0]["origin"], "saved-proof.json")

    def test_invalid_url_and_nonblocking_observation(self):
        url = "https://example.org/project"
        rows = decide([url, "https://user@example.org/project"],
                      [{"url": url, "do_not_retry": False}])
        self.assertEqual([row["decision"] for row in rows],
                         ["no_saved_exact_restriction", "invalid_url"])


    def test_denial_and_both_imperva_200_response_shapes(self):
        self.assertEqual(detect_access_barrier(403, b"Forbidden"), "explicit_http_denial")
        denial = b'<iframe src="/_Incapsula_Resource?x=1">Request unsuccessful. Incapsula incident ID: SAMPLE</iframe>'
        bootstrap = b'<meta name="robots" content="noindex,nofollow"><script src="/_incapsula_resource?x=1"></script>'
        self.assertEqual(detect_access_barrier(200, denial), "imperva_challenge")
        self.assertEqual(detect_access_barrier(200, bootstrap), "imperva_challenge")
        redirect = b'<meta http-equiv="refresh" content="0;/.well-known/sgcaptcha/?r=study">'
        self.assertEqual(detect_access_barrier(202, redirect), "siteground_challenge")

    def test_legitimate_script_and_ordinary_absence_are_not_denials(self):
        page = b'<script src="/_Incapsula_Resource?x=1"></script><h1>Canine clinical trials</h1>'
        self.assertIsNone(detect_access_barrier(200, page))
        self.assertIsNone(detect_access_barrier(404, b"Not found"))
        self.assertIsNone(detect_access_barrier(429, b"Try again later"))

    def test_cookie_interstitial_is_not_successful_protocol_content(self):
        interstitial = (
            b'<div id="cookie-required"><span id="cookie-domain">example.org</span></div>'
            b'<script>const challengeId = "sample";</script>'
        )
        self.assertEqual(detect_access_barrier(203, interstitial), "cookie_challenge")
        self.assertIsNone(detect_access_barrier(200, b'<p>Cookies must be enabled for preferences only.</p>'))

    def test_overwritten_redirect_capture_is_unusable_for_earlier_attempt(self):
        earlier = b"Clinical protocol for the earlier request"
        later = b'<title>Just a moment...</title>'
        expected = sha256(earlier).hexdigest()
        self.assertTrue(captured_response(200, earlier, expected)["sha256_matches"])
        overwritten = captured_response(200, later, expected)
        self.assertFalse(overwritten["sha256_matches"])
        self.assertIsNone(overwritten["barrier"])


if __name__ == "__main__":
    unittest.main()
