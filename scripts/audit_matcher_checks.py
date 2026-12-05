#!/usr/bin/env python3
"""Run the daily matcher checks in clean-checkout dependency order."""

from pathlib import Path
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
STEPS = (
    (sys.executable, "scripts/build_matcher_data.py"),
    ("node", "scripts/test_matcher_catalog_loading.js"),
    ("node", "scripts/test_matcher_selection.js"),
    (sys.executable, "scripts/test_matcher_selection.py"),
    (sys.executable, "scripts/build_static_site.py"),
    ("node", "scripts/test_matcher_logic.js"),
    (sys.executable, "scripts/validate_production_sync.py"),
)


def main():
    for command in STEPS:
        label = shlex.join(command)
        print(f"RUN {label}", flush=True)
        try:
            result = subprocess.run(command, cwd=ROOT, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            print(f"FAIL {label}: {exc}", file=sys.stderr, flush=True)
            return 1
        if result.returncode:
            print(f"FAIL {label}: exit {result.returncode}", file=sys.stderr, flush=True)
            return 1
    print("DAILY_MATCHER_CHECKS_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
