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
- v1: I write requirements, design and core logic; you draft, review and tutor.
- Every requirement, design item and test has an ID and a trace link
  (STK, SWR, ARC, DD, UT, IT, ST). Test names carry the ID, e.g. test_SWR_012_<what>.

## Hard rules
- Generated code: C89/C99/C11 clean with -Wall -Wextra -Wpedantic -Werror, no dynamic memory.
- Tool code: C11, same warning flags.
- Tests: cmocka 2.x only (needs C99 for test code). No GoogleTest.
- Build: CMake, out-of-source builds in build/.
- Never copy code from ../cliforge-0.4 without telling me and explaining it. Never modify it.
- Never commit to main. Work on branch v1.
- No new dependencies or tools without asking me first.

## Build and test
<fill in after phase 0>

## style
- .clang-format