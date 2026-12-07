Stakeholder needs (draft)
=========================

These describe what users need, not how cliforge works. They are AI-drafted
from ``docs/plan/v1-plan.md``; each one stays ``draft`` until it is edited and
approved.

.. stk:: Schema to parser
   :id: STK-001
   :status: approved

   Describe a command line once in a schema file and get a working C parser for it.

   Why: single source of truth, no hand-written parsing.

.. stk:: Warning-free on C89, C99 and C11
   :id: STK-002
   :status: approved

   The generated parser compiles without warnings under C89, C99 and C11 with
   strict warning flags; generated tests need C99 or newer.

   Why: works with common embedded toolchains.

.. stk:: No dynamic memory
   :id: STK-003
   :status: approved

   Generated code uses no dynamic memory.

   Why: fits safety-critical and embedded rules, and removes allocation failure
   as an error path.

.. stk:: MISRA C:2023 code
   :id: STK-004
   :status: approved

   Generated code is written to MISRA C:2023, with every deviation listed and
   justified.

   Why: users must justify deviations in audits.

.. stk:: Safe rejection of invalid input
   :id: STK-005
   :status: approved

   Invalid input on the command line is always rejected with a clear message and
   a defined return code, never undefined behaviour.

   Why: robust against malformed or hostile command lines.

.. stk:: Schema rules enforced
   :id: STK-006
   :status: approved

   Every rule a schema can express for an option (for example type, range,
   choices, required, conflicts, dependencies, maximum count) is enforced by the
   generated code.

   Why: the schema must mean what it says.

.. stk:: Invalid schemas rejected
   :id: STK-007
   :status: approved

   Every invalid schema is rejected by cliforge with the file, line and reason,
   and no output is generated.

   Why: errors are found at build time, never in the generated parser.

.. stk:: Byte-identical output
   :id: STK-008
   :status: approved

   The same schema and the same cliforge version always give byte-identical
   output in all generated files, regardless of host platform, file path or time.

   Why: reproducible builds and reviews.

.. stk:: Generated tests
   :id: STK-009
   :status: approved

   For each generated parser, cliforge also generates tests that check the
   generated code against the schema and detect errors in it.

   Why: users verify the output without writing tests themselves.

.. stk:: Measurable coverage
   :id: STK-010
   :status: approved

   Coverage of the generated code by the generated tests can be measured with
   common coverage tools, and the tests are designed to reach MC/DC.

   Why: users need coverage evidence in their own process.

.. stk:: Evidence report
   :id: STK-011
   :status: approved

   One run of the kit on a generated parser produces an evidence report with
   test results, coverage, MISRA findings, and traceability from each schema
   rule to its test result.

   Why: low effort to produce tool-confidence evidence.

.. stk:: Docker or native kit
   :id: STK-012
   :status: approved

   The kit runs either in a container (Docker or Podman, rootless included) or
   natively on a machine without containers, with the same commands.

   Why: container tools are not allowed everywhere.

.. stk:: Own toolchain
   :id: STK-013
   :status: approved

   Users can run the kit with their own compiler and C library.

   Why: the evidence only counts for the toolchain that builds the user's product.

.. stk:: Intended use and limitations
   :id: STK-014
   :status: approved

   cliforge documents its intended use and its limitations, so users can
   classify it in their own project.

   Why: users must classify the tool (TCL in ISO 26262, T3 in IEC 61508, TQL in
   DO-178C / DO-330) and need this material.

.. stk:: Schema imports
   :id: STK-015
   :status: approved

   A top-level schema can import other schema files, each under its own
   namespace.

   Why: multi-component projects can share option definitions without name
   clashes.

.. stk:: Markdown reference
   :id: STK-016
   :status: approved

   A Markdown reference is generated for each command line, restating every rule
   cliforge understood from the schema.

   Why: documentation stays in sync with the code, and a reviewer can compare
   cliforge's reading of the schema with their intent.

.. stk:: Compatible within a major version
   :id: STK-017
   :status: approved

   Within a major version, a schema that worked keeps working and the generated
   parser behaves the same, except to fix a documented bug.

   Why: users can upgrade safely.

.. stk:: AI help for schemas
   :id: STK-018
   :status: approved
   :tags: v1.1

   Users can have an AI assistant write, validate and generate schemas from a
   plain description, and cliforge's own validator checks every result.

   Why: low effort to use cliforge, and an AI mistake cannot reach the generated
   code unchecked.

.. stk:: No global state
   :id: STK-019
   :status: approved

   Generated code has no global or static mutable state; all state lives in a
   structure the caller provides.

   Why: the parser can be reused and called from several threads, and its
   behaviour is easy to analyse.

.. stk:: Toolchain recorded
   :id: STK-020
   :status: approved

   The evidence report records the toolchain used: compiler and version, C
   standard, C library, flags and kit version.

   Why: users can match the evidence to the toolchain they qualify.

.. stk:: Known issues list
   :id: STK-021
   :status: approved

   cliforge publishes a list of known bugs that affect generated code, with the
   affected versions and a workaround, kept current for every release.

   Why: users who rely on the kit must be able to check whether a bug affects them.

.. stk:: Deprecation before removal
   :id: STK-022
   :status: approved

   A feature is deprecated with a warning for at least one minor release before
   it is removed in the next major version.

   Why: users get time to change their schemas.

.. stk:: AI help for maintainers
   :id: STK-023
   :status: approved

   Maintainers get AI agents that draft requirements from issues, draft tests
   from requirements and design, and report gaps in the trace; a human approves
   every draft.

   Why: low effort to maintain the project with the traceability intact.

.. stk:: Classification argument starting point
   :id: STK-024
   :status: approved

   Users get a starting point for the tool classification argument of
   ISO 26262-8, IEC 61508-3 and DO-178C / DO-330 that shows which cliforge
   evidence supports each claim. The classification itself remains the user's
   decision.

   Why: users can build their own tool-confidence argument with less effort,
   and know which evidence to attach.

.. stk:: Help for the command line
   :id: STK-025
   :status: approved

   The generated parser can provide a help text for its command line, built from
   the help texts in the schema, that tells a user which options and positional
   parameters exist and how to write them.

   Why: users of the finished program can find out how to use it without a
   separate document.

.. stk:: Known worst-case stack use
   :id: STK-026
   :status: approved

   The worst-case stack use of the generated parser is known and reported for
   each schema.

   Why: users of embedded targets must show that the parser fits their stack
   budget.

.. stk:: Several parsers in one program
   :id: STK-027
   :status: approved

   Parsers that cliforge generated from different schemas can be linked into
   one program without name clashes.

   Why: a program and a component it uses can each have their own command line,
   and the user should not have to rename symbols by hand.

.. stk:: Ready-to-use layer for POSIX programs
   :id: STK-029
   :status: approved

   A user on a POSIX system can use the generated parser without writing any
   glue code: on request, cliforge also generates a separate layer that prints
   errors and help, reads configuration files and returns the exit status for
   the program, while the parser itself stays unchanged.

   Why: most users want a working command line in a few lines, and users who
   must not use standard I/O keep a parser that does not need it.

.. stk:: Generated tests for the layer
   :id: STK-030
   :status: approved

   When cliforge generates the convenience layer, it also generates unit tests
   and system tests for it that check the layer against its requirements and
   detect errors in it.

   Why: users of the layer can verify it without writing tests themselves.

.. stk:: Test report for the layer
   :id: STK-031
   :status: approved

   One run of the kit on a generated layer produces a test report with the
   results of its tests, its coverage and its traceability, kept apart from the
   evidence report of the parser.

   Why: users can show how the layer was verified, while the claim for the
   parser stays unchanged.

.. stk:: Options from a configuration file
   :id: STK-028
   :status: approved

   A program that uses the convenience layer can take its options from a file,
   so that a user need not type them on the command line, and cliforge generates
   a template of that file with every option and its default value.

   Why: build and test infrastructure can set up options by editing a file, and
   keep that file under configuration control.
