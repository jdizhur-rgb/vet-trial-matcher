import hashlib
import json
import unittest

if __package__:
    from .audit_studypage_capture import extract_capture
else:
    from audit_studypage_capture import extract_capture


def encode(islands):
    return ("<main></main>" + "".join(
        f'<script type="application/json" id="{key}">{json.dumps(value)}</script>'
        for key, value in islands.items()
    )).encode()


class StudyPageCaptureTests(unittest.TestCase):
    def setUp(self):
        self.body = encode({
            "d_avma_study_data": {"vct_code": "VCT26005984"},
            "d_sv_values": {"publicId": "526334", "studyEndDate": "May 31, 2027",
                            "csrfToken": "do not copy", "oaicLeadToken": "do not copy"},
            "d_sv_flags": {"is_active": True, "join_button_enabled": False},
            "d_sv_content": {"name": "Owner study", "description": "A clinical treatment",
                             "requirements": "Screening needed"},
            "d_sv_locations_display": [{"name": "Named campus", "location": "Davis, CA"}],
        })

    def parse(self, body, **kw):
        return extract_capture(body, sha256=hashlib.sha256(body).hexdigest(), http_status=200, **kw)

    def test_parses_substantive_exact_protocol_behind_empty_dom(self):
        row = self.parse(self.body, expected_avma="VCT26005984", expected_public_id="526334")
        self.assertEqual(row["exact_page_labels"]["studyEndDate"], "May 31, 2027")
        self.assertEqual(row["listed_locations"][0]["name"], "Named campus")
        self.assertFalse(row["public_state_flags"]["join_button_enabled"])
        self.assertNotIn("do not copy", json.dumps(row))
        self.assertNotIn("recruitment_end", row)

    def test_refuses_wrong_id_even_if_html_returns_success(self):
        with self.assertRaisesRegex(ValueError, "expected exact AVMA"):
            self.parse(self.body, expected_avma="VCT26005983")
        with self.assertRaisesRegex(ValueError, "expected exact StudyPages"):
            self.parse(self.body, expected_public_id="999999")

    def test_refuses_http_200_access_challenge(self):
        body = b'<html><title>Just a moment...</title><form id="challenge-form"></form></html>'
        with self.assertRaisesRegex(ValueError, "interactive_challenge"):
            self.parse(body, expected_public_id="526334")

    def test_refuses_changed_capture(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            extract_capture(self.body + b" ", sha256=hashlib.sha256(self.body).hexdigest(),
                            http_status=200, expected_public_id="526334")

    def test_rejects_mime_shell_without_substantive_text(self):
        shell = encode({"d_sv_content": {"name": "Looks official"}, "d_sv_values": {"publicId": "9"}})
        with self.assertRaisesRegex(ValueError, "no substantive protocol"):
            self.parse(shell, expected_public_id="9")


if __name__ == "__main__":
    unittest.main()
