"""Sphinx configuration for the cliforge v1 requirements and traceability docs."""

project = "cliforge v1"
author = "Shrikant Sagar"

extensions = ["sphinx_needs"]

exclude_patterns = ["plan"]

# Need types: one per item in the trace chain (see docs/plan/v1-plan.md).
needs_types = [
    {"directive": "stk", "title": "Stakeholder need", "prefix": "STK-", "color": "#BFD8D2", "style": "node"},
    {"directive": "swr", "title": "Software requirement", "prefix": "SWR-", "color": "#FEDCD2", "style": "node"},
    {"directive": "arc", "title": "Architecture element", "prefix": "ARC-", "color": "#DF744A", "style": "node"},
    {"directive": "dd", "title": "Design item", "prefix": "DD-", "color": "#DCB239", "style": "node"},
    {"directive": "ut", "title": "Unit test", "prefix": "UT-", "color": "#B3D9FF", "style": "node"},
    {"directive": "it", "title": "Integration test", "prefix": "IT-", "color": "#8CB8E6", "style": "node"},
    {"directive": "st", "title": "System test", "prefix": "ST-", "color": "#6699CC", "style": "node"},
]

# IDs look like STK-001; every need must give one explicitly.
needs_id_required = True
needs_id_regex = r"^(STK|SWR|ARC|DD|UT|IT|ST)-[0-9]{3}$"

# Write needs.json into the build output; scripts/check_trace.py reads it.
needs_build_json = True

# Link types for the trace chain:
#   SWR satisfies STK; ARC and DD implement SWR;
#   UT verifies DD, IT verifies ARC, ST verifies SWR.
needs_links = {
    "satisfies": {"incoming": "is satisfied by", "outgoing": "satisfies"},
    "implements": {"incoming": "is implemented by", "outgoing": "implements"},
    "verifies": {"incoming": "is verified by", "outgoing": "verifies"},
}

# Every item must link to the level above it. A need that matches a filter
# below raises a warning, which fails the build under -W.
# Every stakeholder need has at least one SWR, except those tagged v1.1.
needs_warnings_always_warn = True
needs_warnings = {
    "swr_without_stk": "type == 'swr' and len(satisfies) == 0",
    "arc_without_swr": "type == 'arc' and len(implements) == 0",
    "dd_without_swr": "type == 'dd' and len(implements) == 0",
    "ut_without_dd": "type == 'ut' and len(verifies) == 0",
    "it_without_arc": "type == 'it' and len(verifies) == 0",
    "st_without_swr": "type == 'st' and len(verifies) == 0",
    "stk_without_swr": "type == 'stk' and 'v1.1' not in tags and len(satisfies_back) == 0",
}
