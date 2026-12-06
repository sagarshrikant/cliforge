# cliforge v1 – decisions

Dec 6, 2026 · @Shrikant Sagar

Answers to the review of `v1-plan.md`. The plan has been updated to match.

| # | Topic | Decision |
| --- | --- | --- |
| D-01 | STK-018 scope | User-facing MCP server and skills are v1.1. Contributor and maintainer agents are v1. |
| D-02 | Stakeholder need count | 18 STK is the draft count. |
| D-03 | Who writes STK | The AI drafts them; you edit and approve each one. |
| D-04 | Open questions | None remain. |
| D-05 | MISRA (STK-004) | The kit checks MISRA C:2012 with cppcheck; users supply the rule texts. The code is written to MISRA C:2023; users may confirm with their own checker. |
| D-06 | MC/DC | Tests are designed for MC/DC. The Docker kit pins GCC 14 or newer and measures it. The native kit with an older compiler reports statement and branch coverage and says MC/DC was not measured. |
| D-07 | ID spaces | cliforge's own items use STK/SWR/ARC/DD/UT/IT/ST. Generated tests carry `GT-<option>-<rule>` plus the cliforge SWR that defines the rule. The evidence report maps schema rule → GT test → result. |
| D-08 | Branches | "Never commit to main" applies to the AI. You merge `v1` into `main` by pull request at release. Branch `0.4.x` is created from tag `v0.4.0`. |
| D-09 | Compatibility (STK-017) | Same behaviour within a major version. Patch releases change output only to fix a documented bug. |
| D-10 | Host platforms | v1 supports Linux x86-64 and AArch64. |
| D-11 | Toolchain approval | The approved toolchain is the list below. Anything else: ask first. |
| D-13 | Test names | A cmocka test carries its own ID: `test_<UT\|IT\|ST>_<nnn>_<what>`. The test item in the docs links to what it verifies. `UT-000` is reserved for infrastructure tests and needs no item. |
| D-12 | Housekeeping | You add `v1-architecture.png`. "Build and test" in CLAUDE.md is filled in during phase 0. |

## Approved toolchain (D-11)

Taken from the plan; remove or change entries as needed.

- Build: CMake, Ninja
- Scripting: Python 3 with venv (needed by Sphinx, sphinx-needs, gcovr and the trace checker)
- Compiler: GCC 14 or newer (Docker kit); the user's own compiler for the native kit
- Tests: cmocka 2.x
- Coverage: gcov, gcovr
- Static analysis: cppcheck with the MISRA add-on
- Documentation and traceability: Sphinx, sphinx-needs
- Formatting: clang-format
- Containers: Docker, Podman (rootless supported)
- Version control and CI: git, GitHub
