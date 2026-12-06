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
| D-14 | Dynamic memory | Generated code never uses dynamic memory, for every user, QM included; there is no second profile. A command-line parser needs memory that is known from the schema and `argc`, so the heap gains little and costs an extra failure path and a second set of tests and evidence. Open-ended input (repeatable options) is handled by a maximum count in the schema or caller-provided storage with a capacity; exceeding it is a defined error. Revisit only if a real feature request needs unbounded input. STK-003 (no dynamic memory) and STK-019 (no global state) are separate needs. |
| D-15 | Offline use | The native kit needs network access during setup in v1. Use without network access is a documented limitation (STK-014), not a v1 requirement. |
| D-16 | Target board | Running the kit's tests on a target board is out of v1. "Own compiler" means a compiler whose test binaries run on the kit machine (or under an emulator the user configures). This is a documented limitation (STK-014). STK-013 (own toolchain) and STK-020 (toolchain recorded in the report) are separate needs. |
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

## Notes for phase 2

Points raised while reviewing the stakeholder needs. The software requirements (SWR) must cover them.

**Definitions the SWRs must give**
- STK-002: the exact warning flags and the compilers; generated tests need C99 or newer.
- STK-003: the forbidden calls (`malloc`, `calloc`, `realloc`, `free`); whether VLAs, `alloca` and large stack use are allowed.
- STK-019: what counts as global or static mutable state (file-scope variables, `static` locals, `errno`, `getenv`).
- STK-005: the classes of invalid input; what "clear message" means (names the option and the reason); whether the message goes to stderr or is returned for the caller to print.
- STK-007: the list of invalid-schema error classes; no output is generated; an error in an imported file names that file and line.
- STK-008: which inputs may change the output (schema, imports, cliforge version) and which may not (path, time, environment, host); the two host platforms (D-10).

**New requirements to write**
- Worst-case stack usage of the generated parse function, documented per schema; no recursion; reported from `-fstack-usage` in the evidence report.
- STK-004: no deviation from mandatory MISRA rules; check that MISRA C:2023 covers C90, C99 and C11 against the guideline text; list the rules cppcheck does not cover as checked by review.
- STK-005: evidence that there is no undefined behaviour (fuzzing or sanitizers).
- STK-006 and STK-016: each rule has a generated test (`GT-<option>-<rule>`), and the Markdown reference lists every rule, so completeness can be checked against STK-006.
- D-14: maximum count in the schema, or caller-provided storage with a capacity; exceeding it is a defined error.
- STK-009: the test generator works from the checked model, independent of the C generator.
- STK-010, STK-011, STK-012: cmocka, gcov, GCC 14 or newer for MC/DC (D-06), cppcheck against MISRA C:2012, pinned package list, setup script, Podman support.
- STK-020: the manifest fields (compiler and version, C standard, C library, flags, kit version).
- STK-014: the limitations document lists the MISRA C:2012 and partial-rule check, MC/DC only with GCC 14 or newer, no offline use (D-15), no target-board execution (D-16), and that cliforge is not certified. Each claim is reviewed against the standard texts before release.

**Imports (STK-015)**
- Errors name the imported file and line (STK-007).
- Import order and path resolution do not change the output (STK-008).
- Rules defined in a library apply in the importing program (STK-006).
- Cycles, missing files and duplicate names are errors.
- One Markdown reference per top-level schema, including the imported rules.

**Releases and process**
- STK-017: a golden regression suite; a validator bug fix that starts rejecting a schema is a documented bug fix and goes on the known-issues list (STK-021).
- STK-021: the known-issues list is a release gate.
- When the rule "every STK has at least one SWR" is turned on in `docs/conf.py`, it must exclude STK-018 (tag `v1.1`).
