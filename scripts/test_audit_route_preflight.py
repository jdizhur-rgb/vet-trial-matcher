import unittest

from audit_route_preflight import decide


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


if __name__ == "__main__":
    unittest.main()
