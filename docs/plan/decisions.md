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
| D-17 | Who writes what | From phase 2 on, the AI drafts requirements, design and core logic, one item at a time, and the user reviews and approves each one and must be able to explain it before approving. The user still writes the safety argument (phase 8) and signs off the release. Because the same AI now drafts requirements, design, code and tests, tests are drafted from the requirement or design item alone in a separate pass, and the golden system-test set gets extra review. |
| D-18 | One output, one compiler, coverage once | There is no user choice of C standard: one generated output that compiles under C89, C99 and C11 (SWR-004, SWR-005). The image pins GCC 14 only; other compilers come through the user's toolchain (STK-013). Coverage (statement, branch, MC/DC) is measured once, on the C11 build. This holds only while the generated code never branches on the standard (for example `#if __STDC_VERSION__`); a later SWR must forbid that. |
| D-19 | v1 feature scope | v1 has the core feature set listed under "v1 feature scope (D-19)" below. The features marked next version are important and come in the next release after 1.0, each with its own stakeholder need. Errors leave the generated parser through a caller-supplied callback, so the parser does not depend on `<stdio.h>`. |
| D-20 | Error reporting | The parser reports only the first error and stops. The callback receives the return code, a fixed reason text for the fault class, and the offending element as typed on the command line (the whole `argv` string, a pointer into `argv`). For a bad value it also receives the option, and for a conflict or a dependency the name of the other option involved; both are fixed names in the generated code, never pointers into `argv` (amended by AD-07). No buffer, no formatting, no allocation; the caller builds the final text. The generated code does not use `snprintf`, which is not declared under `-std=c89`. |
| D-21 | Schema grammar and schema errors | The v1 schema grammar is a design document in `docs/design/`, drafted from section 6 of the 0.4 spec after the STK-007 SWRs and trimmed to the v1 scope (D-19) and our rules. cliforge reports every schema error it finds, in file and line order, not only the first. |
| D-22 | Configuration file | Taking options from a configuration file, and a generated template of that file with every option and its default, are in v1 (STK-028). The reading is done by the convenience layer (D-23); the parser has no read callback and does no file access. A schema that enables the configuration file needs `--posix-layer`. There is no precedence between file and command line: an option given in both is the normal count error. Response files (`@file`, token splicing) stay out. See AD-12. The file format and the template are still to be decided. |
| D-23 | Strict core, optional POSIX layer | The generated parser keeps the strict rules of D-14 and D-19 for every user, with no strictness levels. A separate, opt-in convenience layer is in v1, built after the core is stable (STK-029). It may use `<stdio.h>`, `fopen`, `exit` and dynamic memory; it prints errors and help, reads configuration files through the parser's read callback, and returns the exit status. A safety user who does not ask for it never has it in the build. The evidence report and the limitations document state that the layer is outside the tool-confidence claim of the core and report its checks apart (STK-014). D-22 is reserved for the configuration file decision and is not yet taken. |
| D-24 | Schema file format | A schema file is written in a syntax of our own, defined in the schema grammar document, with the extension `.cf` (AD-15). TOML, JSON and YAML were considered and rejected: the grammar must be one the reviewer can read and explain in full (D-17). |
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
- D-18: the generated code does not branch on the C standard (no `#if __STDC_VERSION__`), so coverage measured once on the C11 build holds for all three.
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
- SWR-046: the determinism test needs a Linux AArch64 machine. Check whether GitHub-hosted AArch64 runners are available for this repository; an emulator such as QEMU would be a new tool and needs approval.
- When the rule "every STK has at least one SWR" is turned on in `docs/conf.py`, it must exclude STK-018 (tag `v1.1`).

**Schema errors to list in the STK-007 SWRs**
- A repeatable option without a maximum count (SWR-022, D-14).
- A string option without a maximum length (SWR-025).
- A minimum above the maximum, or a bound outside the range of the option's type (SWR-019).
- An option that is both required and has a default; an option that conflicts with itself or depends on itself (SWR-021, SWR-023, SWR-024). A dependency cycle is not an error: A and B depending on each other means both or neither.
- A conflict or dependency that names an option the schema does not declare; one option that both conflicts with and depends on another.
- These items are now requirement SWR-039, which is the authoritative list.
- Two choices with the same name (SWR-020).
- Two options with the same long name or the same short name; a short name that is not a single character (SWR-027, SWR-028).
- A repeatable positional parameter that is not the last one (SWR-032).
- A default value that breaks the option's own rules: a number outside its range, a text not among the choices, a string longer than its maximum (SWR-035).
- A repeatable option that is not required and declares no default list; an empty list must be written explicitly (SWR-035).
- A default list longer than the maximum count, or with a value that breaks the option's rules (SWR-035).
- An option that is not required and not repeatable and has no declared default, flags included: no value is ever assumed (SWR-035).
- A flag whose default is true, because v1 has no way to switch a flag off (SWR-029). A flag's declared default can only be false in v1.
- Import problems: cycles, missing files and duplicate names (STK-015).

**Design questions for phase 3**
- Decided in AD-04: integers use the `<stdint.h>` fixed-width types, booleans and flags use `uint8_t`; the compile check is still to be run.
- Decided in AD-03 and SWR-104: after a rejection the structure is in a defined "nothing parsed" state.
- Decided in AD-06 and SWR-106: a NULL structure, a negative argc, a NULL argv or a NULL element give a defined "invalid call" code.
- Decided in AD-06: a callback must not call a parser, change the result structure or argv, or leave by longjmp or exit.
- Decided in ARC-006: write to a temporary place and move into the output directory only when every write succeeded. Open for detailed design: how a failure during the moves is undone.
- Decided in SWR-085: a help request returns zero and is recorded in the result, like a flag; reading stops at `--help` or `-h` and the whole-line rules are skipped.
- Decided in AD-05 and SWR-107: a schema-declared prefix on every file-scope identifier.
- Decided in AD-14: an import path is resolved relative to the importing file, joined as text, with `..` allowed and absolute paths rejected.
- Where is the published known-issues list kept at a fixed address (SWR-073): GitHub Pages, or a file in the repository? Decided together with the release job in phase 9.

## v1 feature scope (D-19)

Based on the 0.4 spec (`docs/spec/SPEC.md` on `main`). The SWRs for STK-006 and the fault classes in SWR-012 use only the features in v1.

**In v1**
- Integer types, `bool`, `flag` and `string` options.
- Choice types (named values).
- `file`, `dir` and `path` options, as plain strings: no file-system checks.
- Option qualifiers: short and long names, `required`, `default`, `multiple` with a maximum count.
- `depends-on` and `conflicts`.
- Imports with namespaces (STK-015).
- `--help` and the Markdown reference (STK-016).
- Basic positional arguments.
- Errors delivered to a caller-supplied callback; no `<stdio.h>` dependency in the parser.
- An optional convenience layer for POSIX programs (D-23), generated on request as separate files; it may use standard I/O. The parser itself stays as described above.

**Next version after 1.0** (important, each needs its own stakeholder need)
- `float` and `double` options.
- `alias`.
- `--help-detail`, visibility levels and scoped help.
- Subcommands.
- Compound (record) types.
- Quantity types (`10ms`, `64KiB`).
- Build-time conditions (`ifdef`, `ifkey`).
- Runtime conditions and `allowed` blocks.
- Sensitive options and the i18n hook.

**Not planned yet** (revisit after the next version)
- Response files (`@file`).
- Man-page generator, LSP and VS Code extension, packaging (.deb, .rpm) and the CMake module.

**Out**
- Dynamic storage, which conflicts with D-14.

**Open item: help output**
- D-19 has `--help` in v1, but no stakeholder need covers it. A new stakeholder need, "the generated parser can provide help for its command line", is to be drafted after the STK-016 SWRs (decided: option (a)). How the help text leaves the parser is a design question, as for errors (callback, no `<stdio.h>`).

**STK-018 has no SWRs in v1**
- STK-018 (AI help for schemas) is tagged `v1.1` and has no SWRs on purpose: the feature comes after the core is verified (D-01), and requirements for a design that does not exist yet would be guesses. The one fixed constraint is in the need itself: cliforge's own validator checks every AI result.
- `docs/conf.py` has the rule `stk_without_swr`, which fails the docs build if a stakeholder need without the tag `v1.1` has no SWR.
