#!/usr/bin/env python3
"""Extract public evidence from a saved StudyPages HTML response, without network."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

if __package__:
    from .audit_route_preflight import detect_access_barrier
else:
    from audit_route_preflight import detect_access_barrier


ISLANDS = {
    "d_avma_study_data", "d_avma_studycontent_data", "d_sv_content",
    "d_sv_locations_display", "d_sv_flags", "d_sv_values",
}
STUDY_FIELDS = ("name", "description", "requirements", "responsibilities", "benefits",
                "compensation", "timeCommitment", "speciesListDisplay")
PAGE_FIELDS = ("publicId", "studyStartDate", "studyEndDate", "iacucNumber", "avmaId", "studyCode")
FLAG_FIELDS = ("is_avma_study", "is_active", "is_active_nyr", "is_finished_rec",
               "join_button_enabled", "join_button_action_self_contact")
AVMA_FIELDS = ("diagnosis", "inclusion_criteria", "exclusion_criteria", "intervention_name",
               "potential_benefits", "potential_risks", "funding_source_names")


class PublicIslands(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.current = None
        self.parts = {}
        self.seen = set()

    def handle_starttag(self, tag, attrs):
        self.current = None
        if tag != "script":
            return
        attrs = dict(attrs)
        key = attrs.get("id")
        if key not in ISLANDS or attrs.get("type", "").lower() != "application/json":
            return
        if key in self.seen:
            raise ValueError(f"duplicate public island: {key}")
        self.seen.add(key)
        self.current = key
        self.parts[key] = []

    def handle_data(self, data):
        if self.current is not None:
            self.parts[self.current].append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None


def allow(mapping, fields):
    return {k: mapping[k] for k in fields if k in mapping and mapping[k] not in (None, "")}


def extract_capture(body, *, sha256, http_status, expected_avma=None, expected_public_id=None):
    """Check body integrity and exact identity before extracting an allowlist."""
    if not expected_avma and not expected_public_id:
        raise ValueError("an expected exact AVMA code or StudyPages public ID is required")
    if expected_avma and not re.fullmatch(r"VCT\d{8}", expected_avma):
        raise ValueError("invalid expected AVMA code")
    if expected_public_id and not re.fullmatch(r"\d+", expected_public_id):
        raise ValueError("invalid expected StudyPages public ID")
    digest = hashlib.sha256(body).hexdigest()
    if digest != sha256:
        raise ValueError("capture does not match the attempt's SHA-256")
    barrier = detect_access_barrier(http_status, body)
    if http_status != 200 or barrier:
        raise ValueError(f"no successful public content ({barrier or http_status})")
    parser = PublicIslands()
    parser.feed(body.decode("utf-8", errors="replace"))
    parser.close()
    islands = {k: json.loads("".join(v)) for k, v in parser.parts.items()}
    page = islands.get("d_sv_values") or {}
    avma = islands.get("d_avma_study_data") or {}
    if expected_avma and avma.get("vct_code") != expected_avma:
        raise ValueError("capture does not contain the expected exact AVMA identity")
    if expected_public_id and str(page.get("publicId")) != expected_public_id:
        raise ValueError("capture does not contain the expected exact StudyPages identity")
    content = islands.get("d_sv_content") or {}
    if not content.get("name") or not any(content.get(k) for k in ("description", "requirements")):
        raise ValueError("no substantive protocol in public data")
    locations = islands.get("d_sv_locations_display") or []
    return {
        "sha256": digest,
        "confirmed_avma_code": avma.get("vct_code"),
        "exact_page_labels": allow(page, PAGE_FIELDS),
        "public_state_flags": allow(islands.get("d_sv_flags") or {}, FLAG_FIELDS),
        "listed_locations": [allow(loc, ("name", "location")) for loc in locations],
        "published_study_text": allow(content, STUDY_FIELDS),
        "published_avma_fields": allow(islands.get("d_avma_studycontent_data") or {}, AVMA_FIELDS),
        "interpretation_required": (
            "Dates and portal flags are labels, independently classify their scope and meaning. "
            "Identity and captured content do not prove current open enrollment, complete roster or eligibility."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--http-status", required=True, type=int)
    parser.add_argument("--expected-avma")
    parser.add_argument("--expected-public-id")
    args = parser.parse_args()
    try:
        fields = extract_capture(args.capture.read_bytes(), sha256=args.sha256,
                                 http_status=args.http_status, expected_avma=args.expected_avma,
                                 expected_public_id=args.expected_public_id)
    except (OSError, ValueError, AttributeError, TypeError) as exc:
        parser.exit(1, f"capture unresolved: {exc}\n")
    print(json.dumps(fields, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
