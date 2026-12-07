# cliforge v1 – requirements-driven rewrite: plan and architecture

Dec 6, 2026 · @Shrikant Sagar

Decisions so far: rewrite with the old code as reference only, C output only for v1, Sphinx + sphinx-needs for requirements and traceability, cmocka 2.x for tests (test code in C99; generated code stays C89-clean), and a tool-confidence kit aimed at ISO 26262-8, IEC 61508-3 and DO-178C/DO-330.

## Goal and the tool-confidence claim

cliforge v1 does not claim to be certified. It makes its own output verifiable, so users can avoid qualifying the tool. With every generated `cmdline.c` and `cmdline.h`, cliforge also generates requirements-based cmocka tests, and it ships a Docker image that runs them and produces evidence (test results, coverage, traceability) that users can attach to their safety case.

In every standard below, a code generator needs qualification only when errors in its output could reach the product undetected. Generated tests that run in the user's build are the detection mechanism.

| Standard | How the tool is classified | What cliforge's kit supports |
| --- | --- | --- |
| ISO 26262-8, clause 11 | Tool impact TI2 (a code generator can introduce errors). With generated tests that detect errors with high probability, tool error detection is TD1, giving **TCL1**: no qualification needed | Generated tests, a tool use case description, the Docker evidence run, and a template for the TCL argument |
| IEC 61508-3, 7.4.4 | Class **T3**: the output becomes part of the executable | Evidence that the output is verified, plus documented tool behaviour and known limitations |
| DO-178C / DO-330 | A tool whose output goes into airborne software needs qualification only if that output is not verified by other means | Generated tests and coverage as the verification of the output; a TQL is needed only if the user relies on the tool instead of verification |

The exact classification is always the user's decision in their project. cliforge provides the material; the user's safety team makes the argument. Each claim in the shipped kit should be reviewed against the standard texts before release.

## The three parts

| Part | What it is | Who it serves |
| --- | --- | --- |
| 1. Generator + verification kit | cliforge generates `cmdline.c`/`.h`/`.md` from a top-level `.cf` that can import other `.cf` files, plus unit and system tests for the generated parser. The kit runs them in Docker, or natively without Docker, and produces a report users can hand in | Users of any safety level |
| 2. cliforge's own verification | Evidence that cliforge itself is trustworthy: deterministic, detects every schema fault, backward compatible within a major version, with a public known-issues list | Users who must justify using the tool |
| 3. AI infrastructure | For users (v1.1): MCP server and skills to write, validate and generate. For contributors and maintainers (v1): agents from issue to requirement, implementation, tests, review, merge and release, with humans approving each step | Users, contributors, maintainers |

## Part 1 details: the kit with or without Docker

- **Docker image** with everything pinned: compiler, CMake, Ninja, cmocka, gcov + gcovr, cppcheck with the MISRA add-on (users supply the rule texts). GCC 14 or newer, so MC/DC is measured. Works with rootless Docker and Podman.
- **Native setup** for machines where Docker is not allowed: a package list with exact versions, a setup script, and the same CMake test entry point, so the commands are identical with or without the container.
- **Your own toolchain:** users point the kit at their compiler with a CMake toolchain file and run the tests with their compiler, version, C standard, C library and flags. The report records all of these (an environment manifest), so the evidence matches the toolchain they qualify.
- **MC/DC on the generated code:** the tests are designed for MC/DC. The Docker kit pins GCC 14 or newer and measures it (`-fcondition-coverage`). The native kit with an older compiler reports statement and branch coverage and states that MC/DC was not measured.

## Generated code: one strict profile

The generated code is always built to the strictest level: MISRA C:2023 with listed deviations, no dynamic memory, and tests designed for MC/DC. No separate QM and ASIL profiles. Reasons:

- Strict code costs a QM user nothing; it simply works.
- Two profiles would double the verification and the evidence, and a user could pick the wrong one.
- The generated code is small and repetitive, so the strict profile is cheap to keep.

What users can choose is only how much they *report*: a QM project may ignore the MC/DC column. The code and the tests stay the same.

## Part 2 details: verifying cliforge itself

Not a formal certification, but enough for a user to trust the tool:

- **Determinism:** the same input generates byte-identical output across repeated runs and across the supported host platforms (v1: Linux x86-64 and AArch64). A CI test runs each golden schema several times and compares.
- **Fault detection:** a corpus of invalid schemas, one or more per error class, each must be rejected with the right file, line and message. Fuzzing of the schema reader finds crashes and hangs.
- **Golden regression suite:** a set of schemas whose generated output is stored. Any change in output must be explained in the changelog.
- **Known issues:** every bug that affects generated code is listed with affected versions and a workaround.
- **Compatibility policy (semantic versioning):** within a major version, a schema that worked keeps working and generates code with the same behaviour. Patch releases change output only to fix a documented bug, and say so. Features are deprecated with a warning for at least one minor release, and removed only in the next major version.

**Known risk, common cause:** the C generator and the test generator share the lexer, parser and validator, so a misreading there would produce a wrong parser and matching wrong tests. Mitigations: the strongest verification goes to that front end (requirements-based tests plus MC/DC); a hand-written golden system-test set that does not use the test generator; and the kit tells users to review the generated Markdown reference, which restates what cliforge understood from the schema.

## Project plan

The work runs down the left side of the V and back up the right, in the same repo, on a `v1` branch. When v1 is ready it is released as **1.0.0** and you merge `v1` into `main` by pull request; the old line continues on a `0.4.x` branch (created from tag `v0.4.0`) for bug fixes only, with a note recommending the upgrade. The jump to 1.0.0 follows semantic versioning: the output and test setup change in ways that break 0.x users. Effort figures are rough guesses in focused evenings or half-days, not commitments.

| Phase | Deliverable | You do | AI does | Rough effort |
| --- | --- | --- | --- | --- |
| 0. Setup (done) | `v1` branch, Sphinx + sphinx-needs skeleton, cmocka, dev Docker image, CI skeleton, trace checker (sphinx-needs plus a small script, no AI), CLAUDE.md with the ownership rules | Review and approve | Scaffolding | 1 session |
| 1. Stakeholder requirements (done) | 23 stakeholder needs (AI-drafted, approved by you; see `docs/stakeholder/needs.rst`) | Edit and approve; decide what cliforge promises | Draft, flag gaps | 1 session |
| 2. Software requirements (done) | Testable software requirements with IDs, each linked to a stakeholder need | Review and approve each requirement, one at a time | Draft each requirement from the STKs, the notes for phase 2 and the 0.4 feature list; requirements agent built from the approved ones | 2–3 sessions |
| 3. Architecture (done) | Component diagram, interfaces, data model, 3–4 design decision records | Review, decide and approve | Draft the options, trade-offs and the architecture | 2 sessions |
| 4. Detailed design | One page per component: functions, data, error handling, limits | Review and approve each page | Draft each page | 2–3 sessions |
| 5. Implementation + unit tests | Lexer → parser → validator → C generator → test generator, each with cmocka tests linked to the design | Review and approve each step; explain every line before approving | Draft the code and tests; tutor; test agent built here, drafts tests from the design | Several weeks of evenings |
| 6. Integration tests | `.cf` → generated code compiles warning-free under C89, C99 and C11 | Review and approve the cases | Draft cases | 2 sessions |
| 7. System tests | The generated parser behaves correctly for each software requirement, run as real binaries | Review and approve the cases | Draft cases, check trace coverage | 2–3 sessions |
| 8. Tool-confidence kit | Docker evidence runner, report (results, coverage, traceability), tool-use description, known limitations, TCL argument templates | Write the safety argument | Generate the report plumbing | 3 sessions |
| 9. Release v1.0 | Tagged release, changelog, migration note for 0.x users | Sign off | Release notes | 1 session |

Each phase ends with a short review against your rule: you can explain every requirement, design decision and line of core code.

## Stakeholder requirements

The stakeholder needs (STK-001 to STK-023) are approved and live in `docs/stakeholder/needs.rst`, the single source. They describe what users need, not how cliforge works. Each software requirement in phase 2 must link to one of them. STK-018 is tagged `v1.1`.

**MISRA decision (STK-004):** the code is written to MISRA C:2023. The kit checks MISRA C:2012 with the cppcheck MISRA add-on, because the add-on targets 2012; users supply the rule texts. The add-on does not cover every rule; the uncovered rules are listed as checked by review. Users may confirm with their own checker.

## Architecture

![cliforge v1 architecture](v1-architecture.png)

The tool is a straight pipeline: lexer, parser, validator, then two generators. The new part is the test generator: from the same checked model it writes cmocka tests, each tagged with the software requirement and the schema rule it checks. The evidence runner compiles the generated code with those tests, measures coverage and writes the report users attach to their safety case.

**Design decisions to make in phase 3** (each becomes a short decision record):

1. **Memory model of the tool:** fixed-size arrays like today (the model is about 37 MB) or a bounded arena allocator. The tool itself runs on a PC, so this is about simplicity and predictability, not target constraints.
2. **Validator as its own stage:** today the parser both reads and checks. Splitting them gives each schema rule one place, one requirement and one test.
3. **Test generator input:** generate from the checked model (independent of the C generator's code) so a bug in the C generator is caught, not copied into the tests. This independence is what makes TD1 believable.
4. **Output determinism:** stable ordering and no timestamps in generated files, so the same input always gives byte-identical output (STK-008).

## Repo layout and traceability

Every item has an ID and links to the level above it. sphinx-needs builds the trace matrix and flags anything without a link, so a gap shows up in CI, not in an audit.

**The trace chain:**

1. Stakeholder need `STK-xxx`
2. Software requirement `SWR-xxx`, links to a `STK`
3. Architecture element `ARC-xxx` and design item `DD-xxx`, linked to the `SWR` items they implement
4. Tests: unit test `UT-xxx` links to a `DD`; integration test `IT-xxx` links to an `ARC`; system test `ST-xxx` links to a `SWR`
5. Test results from CI are imported back, so each test shows passed or failed in the docs

In cmocka tests, the ID goes in the test name and a comment, for example `test_UT_012_required_option_missing`. The test's own ID (`UT`, `IT` or `ST`) is in the name, and the test item in the docs links to what it verifies, so a small script can match results to requirements through the chain.

**Two ID spaces:**

- **cliforge's own items** (`STK`, `SWR`, `ARC`, `DD`, `UT`, `IT`, `ST`) describe the tool and trace as above.
- **Generated tests** carry `GT-<option>-<rule>` and name the cliforge `SWR` that defines that rule. They are written for the user's schema, so they do not need the user to have cliforge's IDs.
- The evidence report maps each schema rule to its `GT` test and the test result.

**Proposed layout on the `v1` branch:**

```
cliforge/
  docs/
    stakeholder/        STK needs
    requirements/       SWR requirements
    architecture/       ARC items, diagrams, decision records
    design/             DD pages, one per component
    verification/       test plan, trace matrix, reports
    tool-confidence/    intended use, limitations, TCL / T3 / TQL templates
  src/                  lexer, parser, validator, cgen, tgen, main
  tests/
    unit/               cmocka, one folder per component
    integration/        .cf in, compile checks out
    system/             generated binaries against SWR cases
  kit/
    docker/             evidence runner image
    report/             scripts that build the evidence report
  agents/               requirements, test and trace agents
  .claude/skills/       write-requirement, test-from-requirement, review-design
  CLAUDE.md             ownership rules for working with AI
```

The old `tools/utest_agent` and GoogleTest suites stay on `main` and are not carried over.

## AI agents and how they stay under review

The agents speed up drafting; you remain the approver of record. Every agent output lands as a pull request or a draft file you review, never directly in `main`. This is also your AI showcase, built on a project you own.

| Agent | Input | Output | Built with |
| --- | --- | --- | --- |
| Requirements agent | A GitHub issue (feature request or bug) | Draft `SWR` entries linked to a `STK`, with wording checked for testability | Skill `write-requirement` (your rules and one good example); MCP tool to read issues |
| Test agent | One `SWR` or `DD` item | Draft cmocka tests with IDs: normal, boundary and error cases | Skill `test-from-requirement`; RAG over your requirements and design pages |
| Trace agent | The sphinx-needs trace matrix and CI test results | List of gaps: requirements without tests, tests without requirements, failing links | MCP tools `trace_matrix`, `test_results`; runs in CI |

**Rules for all three:**

- Drafts only: you approve every requirement and every test before merge.
- Each output records which agent, model and skill version produced it, so the process is traceable too.
- The trace agent only reads. It never edits requirements or tests.
- Measure it: record how often you change or reject a draft on review, and why.

**When each agent comes in:**

1. **Phase 0:** trace checker, deterministic, no AI. It protects everything from day one.
2. **Phase 1:** the AI drafts the stakeholder needs (23 after review); you edit and approve each one.
3. **Phase 2, first half:** the AI drafts the software requirements from the stakeholder needs and the notes for phase 2; you review and approve each one.
4. **Phase 2, middle:** build the requirements agent: the `write-requirement` skill (your rules plus 2–3 approved requirements as examples) and an MCP tool that reads GitHub issues.
5. **Phase 2, second half:** the agent drafts requirements from issues; you review each one.
6. **Phase 5:** test agent, once the design pages exist, because tests trace to the design.

Why this order: the agent's rules and examples should come from requirements you have reviewed and approved, not from its own first guesses.

**Independence risk:** the same AI now drafts requirements, design, code and tests, so a misreading could repeat through all of them. Mitigations: you approve each item; tests are drafted from the requirement or design item alone, in a separate pass that does not read the implementation; and the golden system-test set (see the common-cause risk above) is reviewed with extra care.

## AI features for end users

The agents above help you build cliforge. These would ship with it and help users. Plan them for v1.1, after the core is verified.

| Feature | What the user gets |
| --- | --- |
| cliforge MCP server | Their AI assistant can call `validate_schema`, `generate`, `run_evidence` and `explain_error` directly |
| Skill `write-cliforge-schema` | Their assistant writes correct schemas from a plain description, checked by `validate_schema` before it is shown |
| Skill `tool-confidence-report` | Walks the user through filling in the TCL / T3 / TQL template from their evidence report |

The rule stays the same: AI output is always checked by cliforge's own deterministic validator.

## Contributing, bugs and releases (lightweight)

No ASPICE process for an open-source project. The goal is simple: anyone can contribute by writing a good issue, without implementing anything. The issue is written so that a maintainer, with AI, can turn it straight into a requirement, a fix and a test.

**Contributor:** fills in one of two AI-friendly issue templates.

| Template | Fields |
| --- | --- |
| Bug report | cliforge version, the schema (minimal), the command line used, expected result, actual result, does it affect the generated code? |
| Feature request | Problem in one sentence, example schema, example command line, expected behaviour, acceptance criteria ("done when...") |

**Maintainer (you or a core member):**

1. **Triage:** label `needs-info`, `accepted` or `declined`, with a short reason. Ask for more input only if the template isn't enough.
2. **Implement:** AI drafts the requirement update, the change and the tests from the issue. The requirement and test IDs keep the trace intact.
3. **Review by hand:** you read the diff and the new tests.
4. **Validate:** the full test suite passes, including a backward-compatibility suite of old schemas whose generated output must not change unexpectedly.
5. **Deprecate, don't break:** a changed feature is marked deprecated with a warning for at least one minor release before removal, and listed in the changelog.
6. **Release:** all tests pass, trace matrix has no gaps, changelog and known-issues list updated, then tag.

**The one piece that stays strict:** the **known-issues list** of bugs that affect generated code, with affected versions. Users who rely on the tool-confidence kit must be able to check it.

**Next step:** phase 4, detailed design, starting with the schema grammar document (D-21) in `docs/design/`. The architecture of phase 3 is in `docs/architecture/`: interface (ARC-001 to ARC-003), convenience layer (ARC-004, ARC-005), pipeline (ARC-006) and the decision records AD-01 to AD-14.
