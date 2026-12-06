# CLAUDE.md - cliforge v1

## What this is
- cliforge generates command-line parsers in C from a schema file (C in v1; C++ and Rust later).
- Goal: an open-source tool that process-driven, safety-focused users (ASPICE, ISO 26262,
  IEC 61508, DO-178C) can adopt easily, because it ships requirements, traceability,
  generated tests and evidence for their tool classification. No formal process is followed.
- Long-term: maintained AI-first (agents, RAG, MCP, skills) with human decisions and reviews.
- Plan: docs/plan/v1-plan.md. Old code (read-only reference): ../cliforge-0.4

## Working rules
- I must be able to explain every line I commit.
- Explain before changing anything. Small diffs, one step at a time, wait for my OK.
- v1: you draft requirements, design and core logic, one item at a time; I review and
  approve each one, and I must be able to explain it before I approve it.
- You never commit and never stage (no git add, no git commit). You show me the diff; I commit.
- Every requirement, design item and test has an ID and a trace link
  (STK, SWR, ARC, DD, UT, IT, ST). Test names carry the test's own ID, e.g. test_UT_012_<what>;
  the UT/IT/ST item links to what it verifies.

## Hard rules
- Generated code: C89/C99/C11 clean with -Wall -Wextra -Wpedantic -Werror, no dynamic memory.
- Tool code: C11, same warning flags.
- Tests: cmocka 2.x only (needs C99 for test code). No GoogleTest.
- Build: CMake, out-of-source builds in build/.
- Never copy code from ../cliforge-0.4 without telling me and explaining it. Never modify it.
- Never commit to main. Work on branch v1.
- No new dependencies or tools without asking me first.

## Build and test
- Build and test run in a container (Docker, or Podman with CONTAINER_ENGINE=podman):
  - scripts/dev.sh image   build the image (once)
  - scripts/dev.sh build   cmake configure + build into build/
  - scripts/dev.sh test    ctest
  - scripts/dev.sh docs    sphinx-build -W docs build/docs

## style
- .clang-format