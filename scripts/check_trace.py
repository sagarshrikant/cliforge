#!/usr/bin/env python3
"""Check that cmocka test names and the test items in the docs match.

usage: check_trace.py NEEDS_JSON TESTS_DIR

NEEDS_JSON is the needs.json written by the Sphinx build (build/docs/needs.json).
Every cmocka test function must be named test_<UT|IT|ST>_<nnn>_<what> and have a
matching test item in the docs; every test item in the docs must have a test
function. UT-000 is the infrastructure test and needs no item.
"""
import json
import re
import sys
from pathlib import Path

TEST_TYPES = ("ut", "it", "st")
SKIP_IDS = {"UT-000"}
DEF_RE = re.compile(r"\bvoid\s+(test_\w+)\s*\(\s*void\s*\*\*")
NAME_RE = re.compile(r"^test_(UT|IT|ST)_([0-9]{3})_[a-z0-9_]+$")


def load_test_items(needs_json):
    data = json.loads(Path(needs_json).read_text(encoding="utf-8"))
    needs = data["versions"][data["current_version"]]["needs"]
    return {nid for nid, need in needs.items() if need["type"] in TEST_TYPES}


def scan_tests(tests_dir, items, errors):
    found = {}
    for path in sorted(tests_dir.rglob("*.c")):
        if "fixtures" in path.relative_to(tests_dir).parts:
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for lineno, line in enumerate(lines, 1):
            match = DEF_RE.search(line)
            if not match:
                continue
            name = match.group(1)
            where = f"{path}:{lineno}"
            parts = NAME_RE.match(name)
            if not parts:
                errors.append(f"{where}: malformed test name {name}: "
                              "expected test_<UT|IT|ST>_<nnn>_<what>")
                continue
            test_id = f"{parts.group(1)}-{parts.group(2)}"
            if test_id in found:
                errors.append(f"{where}: duplicate test ID {test_id} "
                              f"(also at {found[test_id]})")
                continue
            found[test_id] = where
            if test_id not in SKIP_IDS and test_id not in items:
                errors.append(f"{where}: {test_id} has no test item in the docs")
    return found


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    tests_dir = Path(argv[2])
    if not Path(argv[1]).is_file():
        print(f"error: {argv[1]} not found; run scripts/dev.sh docs first",
              file=sys.stderr)
        return 2
    errors = []
    items = load_test_items(argv[1])
    found = scan_tests(tests_dir, items, errors)
    for test_id in sorted(items - set(found)):
        errors.append(f"{test_id}: test item has no test function in {tests_dir}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"trace check passed: {len(found)} test functions, {len(items)} test items")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
