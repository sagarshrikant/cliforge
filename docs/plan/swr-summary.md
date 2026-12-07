# Software requirements by stakeholder need

A reading aid for the end of phase 2. It is not a requirement document: the source of truth is `docs/stakeholder/needs.rst` and `docs/requirements/swr.rst`, and this file is not part of the Sphinx build. Each section gives the stakeholder need, its software requirements in one line each, the decisions the group rests on (D-xx are in `docs/plan/decisions.md`), and what to check as you read.

31 stakeholder needs, 140 software requirements. STK-018 is tagged v1.1 and has none on purpose.

## Cross-cutting decisions that shape many requirements

| Decision | What it means for the requirements |
| --- | --- |
| One strict profile, one output (D-14, D-18) | No dynamic memory for anyone; one generated output that compiles as C89, C99 and C11; coverage measured once, on the C11 build |
| No assumed values | Every optional option declares a default; a schema without one is rejected (SWR-035, SWR-039) |
| First error only for the parser, all errors for the schema (D-20, D-21) | The parse function stops at the first fault in a defined order (SWR-026); cliforge lists every schema error (SWR-041) |
| Errors and help go through a callback (D-19) | The generated parser has no `<stdio.h>` dependency (SWR-014, SWR-085) |
| Strings are pointers into `argv` (SWR-034) | Small structure, short stack; the pointer is valid only as long as `argv` |
| Evidence, not proof | Tests, sanitizers, mutation and review are evidence; the limitations document says so |
| v1 scope (D-19) | Later features (floating point, subcommands, compound and quantity types, conditions) are not covered |

## STK-001 Schema to parser (13)

*Describe a command line once in a schema file and get a working C parser for it.*

| SWR | Says |
| --- | --- |
| 027 Long option syntax | `--name value` and `--name=value` give the same result; the next element is the value even if it starts with `-`; no abbreviations |
| 028 Short option syntax | `-p value` and `-pvalue`; `=` after a short name is part of the value |
| 029 Flag options | A flag takes no value; `--flag=x` is rejected |
| 030 Combined short options | `-abc` read left to right; a value option takes the rest of the element |
| 031 End of options | `--` ends the options; everything after is positional |
| 032 Positional arguments | Matched in order; only the last may be repeatable; `-` is positional; may be interleaved with options |
| 033 Acceptance of valid command lines | Every valid line is accepted, no false rejections |
| 034 Storage of accepted values | Values go into the caller's structure in the option's type; strings as pointers; repeatable options as array and count |
| 035 Values of options that do not appear | The default is stored; a repeatable option stores its default list (possibly empty) |
| 036 Presence of options | A separate record of whether each option appeared |
| 037 Generation of the parser sources | Valid schema and output directory give `cmdline.c` and `cmdline.h` |
| 109 Names of the stored fields | Long name with hyphens as underscores; `f_present`, `f_count`, `help_requested`; one member structure per namespace |
| 102 The cliforge command line | `cliforge --output <dir> <schema>`, `--version`, `--help`, usage error otherwise |

Rests on: bool and flag kept apart, no `--no-` forms (SWR-029); positionals interleaved (SWR-032); output directory must exist (SWR-102). Check: SWR-027 means `--output --verbose` silently takes `--verbose` as the value.

## STK-002 Warning-free on C89, C99 and C11 (4)

| SWR | Says |
| --- | --- |
| 004 Warning-free compilation of the generated sources | GCC, `-std=c89`, `c99`, `c11`, with `-Wall -Wextra -Wpedantic -Werror` |
| 005 Generated tests pass under each C standard | The same tests pass against all three builds of the parser |
| 006 Warning-free compilation of the generated tests | Tests compile clean as C99 and C11; cmocka headers count as system headers |
| 101 No conditional compilation on the environment | Only include guards and the C++ guard; the same code for every standard |

Rests on D-18. Open: how integer types and booleans are expressed under C89 (phase 3).

## STK-003 No dynamic memory (2) and STK-019 No global state (2)

| SWR | Says |
| --- | --- |
| 001 No dynamic memory functions | `malloc`, `calloc`, `realloc`, `free`, `aligned_alloc`, `reallocarray`, `posix_memalign`, `strdup`, `strndup`, `asprintf`, `vasprintf`, `getline`, `getdelim` are not called; library-internal allocation is not covered |
| 002 No run-time-sized stack allocation | No `alloca`, no variable-length arrays |
| 003 No mutable static storage | Only `const` objects with static storage; reading `errno` is allowed |
| 105 Result independent of the earlier contents of the structure | Same command line gives the same values whatever the structure held before; the caller need not initialise it |

Rests on D-14. Check: the list in SWR-001 is a deny-list; an allow-list of library functions is a phase 3 idea.

## STK-004 MISRA C:2023 code (5)

| SWR | Says |
| --- | --- |
| 007 MISRA check of the generated sources | No finding in cppcheck's MISRA add-on (C:2012 rules it covers) beyond the deviation record |
| 008 MISRA deviation record | Each release lists every deviation with rule, code pattern and justification |
| 009 No deviation from mandatory MISRA rules | The mandatory category has no exceptions |
| 010 Rules not covered by the MISRA check | The report lists the rules the tool cannot check, as checked by review |
| 011 Review record for the uncovered MISRA rules | Reviewer, date and outcome per rule per release; carried forward only if the golden output is unchanged |

Rests on D-05. Check: a pass is not a claim of MISRA C:2023 compliance; the 2012-versus-2023 gap is stated in SWR-007.

## STK-005 Safe rejection of invalid input (7)

| SWR | Says |
| --- | --- |
| 012 Rejection of invalid command lines | Unknown option, missing value, value of the wrong type, unexpected argument |
| 013 Defined return code for each fault class | Zero for valid, a named non-zero constant per fault class |
| 014 Error delivery through a callback | The message goes to a caller's callback, never to a stream; a missing callback is safe |
| 015 Content of the error message | The offending element as written, a reason text per class, the option for a bad value, the other option for a conflict or dependency |
| 016 No undefined behaviour on any command line | Sanitizer runs over the generated tests and a generated malformed set find nothing |
| 104 State of the caller's structure after a rejection | Presence false, counts zero, values at their default (or zero or null); holds for every fault class |
| 106 Invalid call of the parse function | Null structure, negative argc, null argv, null element: a code of its own, a message without an element, no undefined behaviour; argc 0 is valid |

Rests on D-20 and AD-03, AD-06, AD-07.

## STK-006 Schema rules enforced (11)

| SWR | Says |
| --- | --- |
| 017 Integer option values | Sign, decimal or `0x` hexadecimal, within the type's range; nothing else |
| 018 Boolean option values | Exactly `true`, `false`, `1`, `0`; case-sensitive |
| 019 Range of an integer option | Bounds inclusive; below the minimum or above the maximum is rejected |
| 020 Choice option values | Exact match with a declared value; no abbreviations, no case folding |
| 021 Required options | A required option that does not appear is rejected |
| 022 Count of an option | Maximum and minimum counts; a non-repeatable option has a maximum of one |
| 023 Conflicting options | Both given, in either order, is rejected |
| 024 Option dependencies | An option without the one it depends on is rejected |
| 025 String option length | Minimum and maximum in bytes; never truncated |
| 026 Order in which violations are reported | Faults in elements left to right, then required and count, then conflicts, then dependencies, in schema order |
| 139 Required and optional positional parameters | A required one without a value is rejected; an optional one without a value gets its default and is recorded as absent; reported after the options |

Check: octal, binary and `_` separators of 0.4 are not accepted (SWR-017); the extra boolean spellings of 0.4 are not accepted (SWR-018).

## STK-007 Invalid schemas rejected (14)

| SWR | Says |
| --- | --- |
| 038 Schema syntax errors | A file that does not follow the v1 grammar is rejected |
| 039 Schema rule errors | A list of semantic errors (repeatable without a maximum, string without a maximum length, no default on an optional option, a flag defaulting to true, reserved names, and so on) |
| 040 Schema import errors | Missing or unreadable file (reported at the import, status 1), import cycle, duplicate namespace |
| 041 Schema error report | Every error found, with file, line and a reason per class, ordered by file and line |
| 042 No output on schema error | No file created, none changed, a failure status |
| 043 Robust schema reading | No undefined behaviour and no hang on malformed or mutated files (10 seconds per run) |
| 044 Schema size limits | Over a documented limit is rejected and the report names the limit |
| 103 Exit status of cliforge | 0 success, 1 schema error, 2 usage error, 3 top-level schema file or output directory error, 4 internal error |
| 108 Schema errors for the prefix | Empty, bad characters, over 16 characters, a name the C library reserves, or declared in an imported file |
| 130 Schema errors for the settings of the layer | A value other than `exit` or `return`, or a setting declared in an imported file |
| 135 Name of the template | The prefix and `.conf` by default; a path separator, an empty or too long name, a name of another generated file, an imported file or a missing enabling setting are errors |
| 110 Schema errors for field names | A keyword of C or C++, two equal field names, a clash with a field the parser adds, a namespace equal to a top-level field, equal enumeration names of two choice options |
| 138 Schema errors for types | A missing or unknown type, a key the type does not use, no choices, choices that differ only in case or hyphen, a flag as positional |
| 140 Schema error for the order of positional parameters | A required positional parameter after an optional one |

Rests on D-21. Open: the v1 schema grammar document (written in design); import path resolution; write-then-move.

## STK-008 Byte-identical output (3)

| SWR | Says |
| --- | --- |
| 045 Repeatable output | Same schema and version give identical files on every run |
| 046 Output independent of the environment | Not affected by directory, paths, time, environment variables, locale; same on Linux x86-64 and AArch64 |
| 047 No unstable content in generated files | No dates, paths, host or user names; LF endings; UTF-8 without a byte order mark |

Open: how the AArch64 run is made in CI.

## STK-009 Generated tests (4) and STK-010 Measurable coverage (2)

| SWR | Says |
| --- | --- |
| 048 Generation of the test sources | The tests are written in the same run, next to the parser |
| 049 Generated tests cover every schema rule | An accepting and a rejecting case per rule, with boundary values, and every way to write an option |
| 050 Identifiers of generated tests | Names carry `GT-<option>-<rule>-<nn>`; a trace table links each to its rule and cliforge requirement |
| 051 Generated tests detect faults in the generated parser | Each fault in the catalogue makes at least one test fail; equivalent faults are listed |
| 052 Generated tests are plain C | C99, cmocka 2.x and the standard library only, no extensions |
| 053 Coverage reached by the generated tests | 100 percent statement, branch and MC/DC of `cmdline.c` on the golden schemas, with unreachable code listed |

Check: SWR-051 covers faults in the generated C, not a misreading of the schema by the shared front end.

## STK-011 Evidence report (7)

| SWR | Says |
| --- | --- |
| 054 One run produces the evidence report | One command builds, tests, measures, checks MISRA and writes the report; success only if all tests pass, every rule has a test, MISRA is clean and statement and branch coverage reach target |
| 055 Test results in the evidence report | Each test with its result; a missing test is listed as not run |
| 056 Coverage in the evidence report | Percentages, counts and uncovered items; MC/DC "not measured" when the compiler cannot |
| 057 MISRA check in the evidence report | Findings, checker and rule set, the uncovered rules and their review records |
| 058 Traceability in the evidence report | Rule to tests to requirement to result; rules without tests and tests without rules are listed |
| 059 Fault detection in the evidence report | On request, the fault-catalogue result for the user's schema; otherwise "not run" |
| 060 Evidence report format | Markdown and JSON with the same content; the JSON states its structure version |

Rests on: failure conditions chosen in SWR-054; fault detection optional.

## STK-012 Docker or native kit (4), STK-013 Own toolchain (1), STK-020 Toolchain recorded (2)

| SWR | Says |
| --- | --- |
| 061 Kit container image | Pinned tool versions; Docker and Podman, rootless |
| 062 Native kit setup | A tool list with exact versions and a setup script that installs, builds cmocka and verifies; Debian 13 is the automatic case |
| 063 Same kit commands in both modes | Same names, options and arguments |
| 064 Same results in both modes | Identical reports apart from date, host and mode, when tool versions match |
| 065 Run the kit with the user's toolchain | A toolchain file for compiler, library and flags; test programs run on the kit machine or under a named emulator |
| 066 Toolchain recorded in the evidence report | Compiler, standards, library, flags, tool versions, cliforge and kit versions, system, architecture, mode and image |
| 067 Recorded toolchain values are read from the tools | Queried, not copied from config; a declared value is marked "declared, not verified" |

Rests on D-15, D-16. Check: coverage and MC/DC need a gcov-compatible compiler; others report "not measured".

## STK-014 Intended use and limitations (4), STK-021 Known issues (3), STK-024 Classification starting point (3)

| SWR | Says |
| --- | --- |
| 068 Intended-use document | What cliforge does, inputs and outputs, roles, tool use cases |
| 069 Limitations document | Every limitation, each with its source decision or requirement |
| 070 Review of classification claims | Every claim reviewed against the standard by a person, recorded with reviewer, date, edition, clause, outcome |
| 128 The layer in the limitations document | The layer is outside the claim for the parser, uses standard I/O, and a user must classify and verify it separately |
| 071 Known-issues entry | Identifier, description, versions, triggering constructs, effect, workaround, fix |
| 072 Known-issues list is complete at release | Every issue labelled as affecting generated code has an entry; a release is blocked otherwise |
| 073 Known-issues list publication | Markdown and JSON at a fixed address and inside the kit, each dated |
| 074 Classification templates | One per standard (ISO 26262-8, IEC 61508-3, DO-178C / DO-330); the answers are the user's |
| 075 Evidence pointers in the templates | Each claim names the cliforge evidence that supports it, or says there is none |
| 076 Boundary statement in the templates | Each starts by saying the classification is the user's decision and cliforge is not certified |

Check: the contents of the templates and documents cannot ship before the SWR-070 review exists; this needs a person who knows the standards.

## STK-015 Schema imports (6)

| SWR | Says |
| --- | --- |
| 077 Schema imports | The top-level schema imports files under namespaces; no nested imports, no positionals in imported files |
| 078 Names of imported options | `--net.port`; no short names for imported options |
| 079 Rules of imported files | Their rules apply unchanged; declaration order is top-level first, then imports in order |
| 080 Conflicts and dependencies across imports | The top-level schema may relate imported options; an imported file only its own |
| 081 Storage of imported option values | A separate part of the structure per namespace |
| 137 Resolution of import paths | Relative to the importing file's directory, joined as text; `..` allowed; absolute, empty, too long or a directory is an error; no canonicalisation or search path |

Rests on AD-14.

## STK-016 Markdown reference (3), STK-025 Help (4)

| SWR | Says |
| --- | --- |
| 082 Generation of the Markdown reference | `cmdline.md`, one for the whole command line including imports |
| 083 Content of the Markdown reference | Every option and positional with names, type, default, required, counts, help text and every rule, each rule with its `<option>-<rule>` identifier |
| 084 Normalised form in the Markdown reference | Shows what the model holds: decimal numbers, explicit counts, complete choice lists, full names |
| 085 Help request | `--help` or `-h` stops reading, delivers help through a callback, records the request, returns zero, skips whole-line rules |
| 086 Content of the help text | A usage line and per option names, type, range or choices, default, required, help text |
| 087 Help text agrees with the Markdown reference | The help text states nothing the reference does not |
| 111 Help text delivered in chunks | One callback call with an array of chunks of at most 500 bytes; joined they are the help text |

Rests on: help text required for every option (SWR-039).

## STK-017 Compatible within a major version (4), STK-022 Deprecation (3)

| SWR | Says |
| --- | --- |
| 088 Schemas keep working within a major version | An accepted schema stays accepted unless a listed bug is fixed |
| 089 Generated parsers behave the same within a major version | Same accept or reject, return code, values, presence, fault class and offending element; wording of messages and help is not behaviour |
| 090 Regression suite | Schemas with command lines, results and generated files of an earlier release, run on every change and release |
| 091 Differences are listed in the changelog | Each difference with its reason; a behaviour difference must refer to a known issue or the release is blocked |
| 092 Deprecation warning | A warning with file, line, feature and replacement; output still generated, success returned |
| 093 Lifetime of a deprecated feature | Removed only in a major release, after a minor release of the previous major that deprecated it |
| 094 List of deprecated features | In the documentation and in the changelog of each release |

## STK-023 AI help for maintainers (4)

| SWR | Says |
| --- | --- |
| 095 Requirements agent | From an issue to draft requirements, linked and checked, never approved by the agent |
| 096 Test agent | From one requirement or design item to draft tests, without reading the implementation |
| 097 Trace agent | Reports gaps equal to the deterministic checks, read-only, in CI |
| 098 Agent outputs are drafts that a person approves | A pull request or draft file; records agent, model, skill version and files read |

## STK-026 Known worst-case stack use (2)

| SWR | Says |
| --- | --- |
| 099 No recursion in the generated code | No function calls itself, directly or indirectly |
| 100 Worst-case stack use in the evidence report | A figure from the compiler for the build described; library functions and callbacks are not included |

## STK-027 Several parsers in one program (1)

| SWR | Says |
| --- | --- |
| 107 Prefix on every identifier of the generated code | Every file-scope identifier starts with the schema's prefix (default `cl`); two parsers with different prefixes link into one program |

Rests on AD-05. Check: two parsers with the same prefix clash by design; the interface documentation says so.

## STK-029 Ready-to-use layer (8), STK-030 Tests for the layer (7), STK-031 Report for the layer (3)

Approved (D-23). The configuration file is in the next section (STK-028).

| SWR | Says |
| --- | --- |
| 112 The layer is generated on request only | `--posix-layer`; `cmdline.c` and `cmdline.h` are byte-identical with or without it |
| 113 Files and names of the layer | `cmdline_posix.c` and `.h`; identifiers start with the prefix and `_posix`; uses only what `cmdline.h` declares |
| 114 One call for the program | One function from argc, argv and the result structure to an exit status |
| 115 Errors on the standard error stream | One line with the reason and the element, option and other option where present; nothing on the standard output |
| 116 Help on the standard output stream | The chunks in order and nothing else |
| 117 Exit status and end of the program | Zero when the parser returns zero, a documented non-zero value otherwise; with `exit` the layer calls `exit` after the message or help text, with `return` it returns; the callbacks never end the program |
| 129 Settings of the layer | `on-error` and `on-help`, each `exit` or `return`, default `exit`, once for the whole schema; they change only the layer files |
| 118 Warning-free compilation of the layer | C89, C99 and C11 with the strict flags, and only C standard library functions |
| 119 Generation of the layer tests | Unit and system tests, plain cmocka in C99 |
| 120 Unit tests of the layer | Output streams replaced by test doubles; success, help, invalid call and every fault class |
| 121 System tests of the layer | A program run as a process; standard output, standard error and exit status compared |
| 122 Coverage reached by the tests of the layer | 100 percent statement, branch and MC/DC of `cmdline_posix.c` on the C11 build |
| 123 Identifiers of the tests of the layer | `GT-layer-<requirement>-<nn>`, in the trace table |
| 124 Tests of the layer detect faults | Every single fault of the layer fault catalogue fails a test |
| 125 The layer report | Markdown and JSON with results, coverage, trace table and toolchain |
| 126 The layer report is kept apart | A file of its own; outside the claim for the parser; separate results |
| 127 MISRA findings of the layer | Listed apart from the parser's, with the layer's deviation record |
| 136 Tests of the configuration file | Every format rule, an option in both places, a repeatable over its maximum, an unreadable file, a nested file, file and line in the message, and the template giving the defaults |

Checks: the default of `on-error` and `on-help` is `exit`; the option name `--posix-layer` and the file and identifier names with `_posix` are my proposals. SWR-118 limits the layer to the C standard library, so it is not POSIX-specific; the name may then be misleading. How unit tests replace the streams and how a system test starts the program is detailed design.

## STK-028 Options from a configuration file (4)

| SWR | Says |
| --- | --- |
| 131 Enabling the configuration file | A schema setting adds `--config-file` and `-C` as an ordinary optional string option; declaring those names, enabling it in an import or without `--posix-layer` is rejected (exit status 2 for the missing option) |
| 132 Format of the configuration file | `name = value` lines, `#` comment lines, long names with namespace, no quoting, flags as bare names; options only |
| 133 Use of the configuration file by the layer | File settings go in front of the command line, one parse call, an option in both places is the count error, no nested files, file and line in the message, an unreadable file is a rejection |
| 134 Template of the configuration file | Written with `--posix-layer`; every default shown commented out, with help, type and range |

Rests on D-22, AD-12 and AD-13. Check: the template is also covered by SWR-135 (its name) and SWR-136 (its tests). Open: the grammar of the two settings, in the schema grammar document.

## Where to look next

The open design questions are in `docs/plan/decisions.md` under "Design questions for phase 3". They are the input to the architecture phase.
