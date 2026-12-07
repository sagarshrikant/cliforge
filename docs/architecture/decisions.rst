Architecture decisions
======================

One record per decision, in the order taken. The ARC items that implement these
decisions are written after the decisions are settled.

AD-01 Shape of the generated parser interface
---------------------------------------------

Status: approved.

**Context.** The interface is the contract between the generated parser and the
user's program, and STK-017 makes it a promise within a major version. It must
satisfy SWR-013 (one parse function that returns a named code), SWR-014 (errors
go to a callback), SWR-085 (help goes to a callback), SWR-034 (the caller
provides the result structure), SWR-003 (no global or static state), and
STK-003 and STK-019 (no dynamic memory, no global state).

**Options.**

- A. One function that takes a structure of callbacks.
- B. One function that takes every callback as its own parameter.
- C. A parser object that is initialised first, then used to parse.

**Decision.** Option A. The generated header declares one parse function and one
callbacks structure, which holds the error callback, the help callback and a
``void *`` for the caller's own data. The shape is illustrated below; the names
and the callback parameters are decided later (the names in AD-05, the callback parameters in AD-07).

.. code-block:: c

   /* illustration only */
   struct cl_callbacks {
       void (*on_error)(void *ctx, /* error details */);
       void (*on_help)(void *ctx, /* help text */);
       void *ctx;
   };

   /* the result is a named code (SWR-013) */
   ... cl_parse(int argc, char **argv, struct cl_args *out,
                const struct cl_callbacks *callbacks);

**Reasons.**

- A later minor release can add a callback field without changing the
  function's signature, which keeps the STK-017 promise at the source level.
- The callbacks and their data live in the caller's structure, so the parser
  holds no state of its own (SWR-003).
- A NULL pointer for the structure, or for either callback, means "none". A
  structure initialised with ``= {0}`` is valid C89 and gives "no callbacks".
- Option B changes the signature with every new callback. Option C adds state
  and a second call for no requirement we have.

**Consequences.** Adding a field changes the size of the structure, so a program
must be recompiled against a newer header. cliforge's output is source code that
the user compiles, so this is acceptable. The interface documentation says so.

AD-02 No typedefs for structures and enumerations
-------------------------------------------------

Status: approved.

**Decision.** The generated interface does not use ``typedef`` to name a
``struct``, ``union`` or ``enum``. The generated code and its documentation
write ``struct cl_args`` and ``enum cl_...`` in full. This applies to AD-01 and to
every later interface decision.

**Reasons.**

- Some coding guidelines that safety-focused users follow discourage or forbid
  such typedefs, and the generated code should be adoptable without a
  deviation.
- The kind of the type is visible at every use.
- Structure tags and typedef names live in different name spaces in C, so
  forward declarations (``struct cl_args;``) work without the header that
  defines the structure.

**Consequences.** Function-pointer types in the callbacks structure are written
as members, as in AD-01. Typedefs for plain scalar types are not covered by this
decision and are decided in AD-04.

AD-03 Contents of the result structure
--------------------------------------

Status: approved.

**Context.** SWR-034, SWR-035 and SWR-036 say what is stored for each option;
SWR-085 sets a flag when help was requested; D-14 forbids dynamic memory.

**Decision.**

- **Layout.** The structure has no nesting per option. Every option has a field
  for its value and a field for whether it appeared (SWR-036). A repeatable
  option has an array with a fixed capacity, a count and a presence field. The
  capacity is a generated constant that comes from the maximum count in the
  schema. The options of each import namespace form one member structure of the
  result structure (``args.net.port``), laid out in the same way (SWR-081;
  amended after AD-05). The structure has a fixed size, so the caller can place
  it on the stack or in static storage.
- **After a rejection.** When the parse function returns non-zero, the structure
  is in a defined "nothing parsed" state: every presence field is false, every
  count is zero, and every value field holds its default or a zero. The parser
  writes directly into the caller's structure and does not work on a copy.
- **Before the call.** The parser resets the structure at the start of every
  call, so the caller need not initialise it, and prior contents are lost. The
  reset uses assignments only, so the parser needs no library header for it.
- **Help.** After a help request (SWR-085) the structure holds the help flag and
  the defaults for everything else.

**Reasons.**

- A layout without a structure per option needs fewer generated types, and
  AD-02 would make each of those types a visible ``struct``.
- A defined state after a rejection lets a caller who ignores the return code
  read no half-parsed data, and lets the generated tests assert "after every
  fault class the structure equals the reset state".
- Working directly in the caller's structure avoids a second copy on the stack,
  which would add to the worst-case stack use reported under SWR-100.

**Consequences.** Values the caller stored in the structure before the call are
overwritten, including on failure. The interface documentation says the caller
must not rely on prior contents. A requirement for the reset at the start of the
call is still to be drafted (SWR-034 to SWR-036 do not state it).

AD-04 C types of the stored values
----------------------------------

Status: approved. Compile test run on GCC 14 with -std=c89, c99 and c11 and
-Wall -Wextra -Wpedantic -Werror: int64_t, INT64_MIN and UINT64_MAX compile
without warnings under all three.

**Context.** The same source must compile under C89, C99 and C11 (SWR-004,
SWR-101). C89 has no ``long long``, ``_Bool`` or ``<stdbool.h>``. SWR-034 requires
a field type that can hold every value of the schema type.

**Decision.**

.. list-table::
   :header-rows: 1

   * - Schema type
     - C type
   * - ``int8`` to ``int64``, ``uint8`` to ``uint64``
     - ``int8_t`` to ``int64_t``, ``uint8_t`` to ``uint64_t`` from ``<stdint.h>``
   * - ``bool``, ``flag``, presence flags, help-requested flag
     - ``uint8_t`` holding 0 or 1
   * - choice
     - ``enum`` with one constant per choice, written in full (AD-02)
   * - ``string``, ``file``, ``dir``, ``path``
     - ``const char *``, a pointer into ``argv`` (SWR-034)
   * - count of a repeatable option
     - ``size_t`` from ``<stddef.h>``

The generated header adds no typedef of its own for a scalar type. It uses the
standard names directly.

**Reasons.**

- The fixed-width types match the schema types exactly. On the v1 hosts
  (D-10) ``int64_t`` is ``long``, so no ``long long`` appears.
- ``uint8_t`` is the same in every standard, so no condition on the standard is
  needed (SWR-101).
- ``size_t`` avoids a schema limit on the maximum count that ``unsigned int``
  would impose.
- Rejected: 32 bits at most (loses 64-bit values), own typedefs from
  ``unsigned char`` to ``long`` (no guarantee of 64 bits), ``<stdbool.h>`` (not
  in C89).

**Consequences.**

- The toolchain must provide ``<stdint.h>`` and ``<stddef.h>``. This goes into
  the documented limitations (STK-014).
- The parser reads integer digits itself into a ``uint64_t`` with overflow
  checks, because ``strtol`` is 32 bits on 32-bit hosts and C89 has no
  ``strtoll``. The generated code contains no 64-bit literal (``LL``, or a
  hexadecimal literal too big for ``long``); limits come from the
  ``<stdint.h>`` macros.
- Check, to be run in the dev image: a file that includes ``<stdint.h>`` and
  uses ``INT64_MIN`` and ``UINT64_MAX`` compiles without a diagnostic under
  ``-std=c89``, ``-std=c99`` and ``-std=c11`` with
  ``-Wall -Wextra -Wpedantic -Werror``.

AD-05 Names in the generated code
---------------------------------

Status: approved.

**Context.** Two generated parsers, for example one in an application and one in
a library, may be linked into one program (STK-015). SWR-037 fixes the output
file names ``cmdline.c`` and ``cmdline.h``. SWR-081 puts the options of an import
namespace in a separate part of the structure.

**Options for keeping two parsers apart.**

- A. A fixed prefix. Two parsers define the same names and the link fails.
- B. A prefix that the schema declares.
- C. A prefix given on the cliforge command line. The schema would no longer
  describe the output by itself, and the generated tests, the reproducibility
  check (SWR-102) and the evidence report would depend on a second input.

**Decision.** Option B.

- The schema has one optional top-level setting, ``prefix``, with the default
  ``cl``. Its syntax goes into the schema grammar document (D-21).
- Every identifier at file scope in ``cmdline.c`` and ``cmdline.h`` starts with
  the prefix: functions (also ``static`` ones), structure and enumeration tags,
  enumeration constants and macros. Functions and tags are lower case
  (``app_parse``, ``struct app_args``); constants and macros are upper case
  (``APP_STATUS_OK``). The include guard is derived from the prefix
  (``APP_CMDLINE_H``).
- The prefix is a lower-case C identifier made of letters, digits and
  underscores, starts with a letter and has at most 16 characters. cliforge
  rejects a prefix that would make the generated names begin with a name that
  the C library reserves for future use, for example ``string`` or ``tool``
  (``is``, ``to``, ``str``, ``mem`` or ``wcs`` followed by a lower-case letter;
  SWR-108).
- The field name of an option is its long name with each ``-`` replaced by
  ``_`` (a long name cannot contain a period). The member name of a namespace
  is the namespace. The names of the presence, count and help fields are in
  SWR-109.
- cliforge reports a schema error, with a message that names the item and the
  reason, when a field name or a namespace is a keyword of C or C++, when two
  options give the same field name (``--max-count`` and ``--max_count``), or
  when a namespace has the same name as a top-level field. It does not rename
  anything.
- The output file names stay ``cmdline.c`` and ``cmdline.h``. A program that
  links two parsers keeps them in two directories and sets its include paths
  accordingly. The interface documentation says so.

**Reasons.**

- The prefix is part of the schema, which stays the single input of the
  generator.
- A schema error is predictable and testable, and it avoids a hidden renaming
  rule. The cost is that an option named for a keyword, such as ``--default``,
  is not allowed; the message says so and the user chooses another name.
- Keywords of C++ are included because the header has C++ linkage guards, so a
  C++ program may include it.

**Consequences.**

- The integration test for this decision links two generated parsers with
  different prefixes into one program and calls both.
- Requirements to draft: the reset at the start of the parse call (AD-03); the
  ``prefix`` setting, its rules and the prefixing of every file-scope identifier;
  the field-name rules and their schema errors.
- Keywords of other target languages are added when those languages come.

AD-06 Preconditions of the parse function
-----------------------------------------

Status: approved.

**Context.** SWR-016 forbids undefined behaviour for any command line; SWR-003
forbids static state; SWR-099 forbids recursion; SWR-100 reports the worst-case
stack use.

**Decision.**

- **Misuse the parser detects.** The parse function returns a defined code for
  an "invalid call" (a fault class of its own, SWR-013) when ``out`` is NULL,
  ``argc`` is negative, ``argv`` is NULL while ``argc`` is above 0, or any
  ``argv[i]`` with ``i < argc`` is NULL. If ``out`` is not NULL it is reset as in
  AD-03. The error callback is called with no offending element. ``argc == 0``
  is valid. The parser reads ``argc`` and never relies on ``argv[argc]`` being
  NULL. It skips ``argv[0]``.
- **Conditions the caller guarantees** (undefined behaviour if broken, and
  documented): every ``argv[i]`` is a NUL-terminated string; the strings stay
  valid and unchanged as long as the caller uses the string pointers stored in
  the structure; no other thread uses the same ``out`` during the call.
- **Thread safety.** Calls with different structures may run in parallel, and
  several threads may read one ``argv`` at the same time (SWR-003).
- **Callbacks.** A callback does not call any generated parser, does not change
  ``out`` or ``argv``, returns normally, and does not use ``longjmp`` or
  ``exit``. The parser calls at most one callback, once, as the last thing it
  does before it returns, so ``out`` already holds its final state.
- **Parameter types.** ``int argc`` and ``char *const *argv``. The second
  accepts the ``char **`` that ``main`` receives without a cast in C89, C99 and
  C11, and says that the parser does not change the vector.

**Reasons.**

- A defined code for a NULL pointer lets a reviewer answer "what happens on
  NULL?" and lets the sanitizer tests (SWR-016) cover it.
- The rule for callbacks keeps the stack figure of SWR-100 honest: the compiler
  cannot follow calls through function pointers, so a callback that parsed again
  would hide stack use. A callback that left by ``longjmp`` would leave the
  structure half written.

**Consequences.**

- Requirements to draft: "invalid call" as a fault class in SWR-013; a sentence
  in SWR-016 that the sanitizer tests cover the invalid-call cases.
- The interface documentation lists the rules for the caller.

AD-07 Callbacks
---------------

Status: approved. String-length test run on GCC 14 with -Wpedantic -Werror: a
600-character literal fails under -std=c89 (limit 509, overlength-strings) and
compiles under c99 and c11.

**Context.** Errors (SWR-014, SWR-015, D-20) and help (SWR-085, SWR-086) leave the
parser through callbacks, with no buffer, no allocation and no ``<stdio.h>``.
AD-06 says that at most one callback is called, once.

**Decision.**

- Both callbacks return ``void`` and take the caller's ``ctx`` first.
- **Error callback.** It receives one pointer to a structure that the parser
  creates on its own stack and that is valid only during the call:

  .. code-block:: c

     /* illustration only; the names follow AD-05 */
     void (*on_error)(void *ctx, const struct cl_error *error);

     struct cl_error {
         enum cl_status status;   /* the return code */
         const char *reason;      /* fixed text for the fault class, never NULL */
         const char *element;     /* the argv string that caused it, or NULL */
         const char *option;      /* option the value belongs to, or NULL */
         const char *other;       /* other option in a conflict or dependency, or NULL */
     };

  ``element`` is the whole ``argv`` string that contained the fault (for example
  ``--port=abc``, or ``abc`` when the value was a separate argument). It is NULL
  when no command-line element is involved, as for a missing required option or
  an invalid call. ``option`` and ``other`` are always the fixed names in the
  generated code (``--port``, ``--net.port``), never pointers into ``argv``.
- **Help callback.** It receives one pointer to a structure that holds an array
  of chunks. The help text is the chunks joined in order:

  .. code-block:: c

     /* illustration only */
     void (*on_help)(void *ctx, const struct cl_help *help);

     struct cl_help {
         const char *const *chunks;
         size_t count;
     };

  Each chunk is a separate string literal of at most 500 bytes. cliforge cuts
  the text into chunks, preferably at line ends. The caller prints the chunks in
  turn or joins them.
- **Growth.** A later minor release only appends fields to the end of
  ``struct cl_callbacks``, ``struct cl_error`` and ``struct cl_help``. A caller
  who sets the callbacks structure with a positional initialiser (C89 has no
  designated initialisers) then keeps working.
- The reason texts and the option names are constants in the generated code, not
  mutable static storage (SWR-002, SWR-003).

**Reasons.**

- A structure per callback lets a later release add information without
  changing the signature (the reason given in AD-01).
- ``option`` and ``other`` cannot point into ``argv``, because the option as
  typed may be part of an ``argv`` string (``--port=abc``, ``-p5``, a bundle
  such as ``-abc``) that is not NUL-terminated at the right place, and the
  parser has no buffer for a copy.
- A single string literal for the help text would break the limits that the C
  standard guarantees for a string literal (509 characters in C89, 4095 in C99
  and C11), and ``-Wpedantic`` reports it. A help text that lists every option
  is likely to pass 4095 characters, so chunking is needed in every standard and
  it removes any size limit on the user's help text.
- Rejected: separate callback parameters (every new item changes the signature),
  one call per help line (breaks "at most one callback, once", AD-06), and a
  character array (unreadable generated source).

**Consequences.**

- D-20 is amended: ``option`` and ``other`` are fixed names from the generated
  code, as above.
- Check, to be run in the dev image: a source file with a string literal of 600
  characters fails under ``-std=c89 -Wall -Wextra -Wpedantic -Werror`` and
  compiles under ``-std=c99``. It confirms the claim above. If C89 does not
  fail, chunking is still needed for the 4095 limit.

AD-08 Stages of cliforge and where file access lives
----------------------------------------------------

Status: approved.

**Context.** cliforge reports three kinds of schema error (SWR-038, SWR-039,
SWR-040), every error it finds, ordered by file and line (SWR-041). It writes
no output when there is an error (SWR-042), must not misbehave on any input
(SWR-043) and writes identical output on every run (SWR-045 to SWR-047). The
C generator and the test generator both trust what the front end produces, so
the front end carries the common-cause risk named in the plan.

**Decision.**

- **Stages.** The pipeline has five parts:

  - the *loader* reads the schema files, follows the imports and resolves their
    paths;
  - the *parser*, which includes the lexer, turns the text of one file into a
    syntax tree and reports only syntax errors;
  - the *validator* takes the syntax trees, applies the schema rules and the
    import rules, reports every violation and produces the *checked model*,
    but only when it found none;
  - the *generators* (C source, tests, Markdown reference) accept only a
    checked model;
  - the *writer* writes the output files.

- **File access at the edges.** The loader is the only code that reads files and
  the writer is the only code that writes them, including the write-then-move
  of SWR-103. Everything between them is a function from text or a model to a
  model or text.
- **Schema rules.** Each schema rule is one function with one identifier, one
  requirement and one test, so that the corpus of invalid schemas maps onto
  them.
- **Syntax errors.** If any file has a syntax error, cliforge reports all syntax
  errors of all files, sorted by file and line, and does not run the validator.
  Rule errors appear once the syntax is clean. The documentation says so.

**Reasons.**

- Each rule has one place, so a reviewer can say where it is enforced, and
  "report every error in order" does not depend on the order of the reading
  code.
- A generator can only receive a checked model, so it needs no checks of its
  own, and an unchecked model cannot reach the output.
- File access at the edges keeps the environment out of the generators
  (determinism), makes SWR-042 simple to keep, and lets unit tests run without
  files.
- Stopping after syntax errors avoids guessing a tree from broken input and the
  invented follow-on errors that would come from it. SWR-041 still holds, since
  cliforge cannot find rule errors in a file it cannot read.

**Consequences.**

- Import errors (SWR-040) are shared between the loader (missing file, cycle) and
  the validator (duplicate namespace). How an import path is resolved is still
  open.
- "Report every error" needs somewhere to hold the list; that is part of the
  memory model of the tool (next decision).
- A single ARC item for the pipeline is written after the four phase 3
  decisions, so that it describes them together.

AD-09 Memory model of the tool
------------------------------

Status: approved.

**Context.** cliforge runs on a PC. It must not misbehave on any input and must
end within 10 seconds (SWR-043). It names the size limit that a schema exceeds
(SWR-044), reports every error it finds (SWR-041) and writes the same output on
every run (SWR-045).

**Options.**

- A. A fixed-size array for each kind of object, as in 0.4. Predictable, but
  every kind has its own limit and the space is wasted (about 37 MB).
- B. One bounded arena.
- C. The heap (``malloc`` and ``free``).

**Decision.**

- Option B. The tool's memory is one block of fixed size, allocated by moving a
  pointer forward and released all at once at the end of the run. The tool calls
  no ``malloc`` function. When the block is full, there is one failure: the
  schema is too large, with the limit named.
- The countable limits (files, options, name length, number of errors and so
  on) are named constants in one place. The arena is large enough for a schema
  at every limit, and a test builds a schema at each limit (SWR-044).
- All state of the tool lives in one context structure that is passed down: the
  arena, the error list and the limits. There is no mutable static variable
  except the backing array of the arena, which only ``main`` refers to.
- The error list is bounded by a documented limit. When it is reached, cliforge
  stops collecting, reports the errors it has and says that further errors
  exist. SWR-041 is amended accordingly.

**Reasons.**

- It gives the tool the predictability that the generated code has: one failure
  path instead of one per allocation, and no leaks or double frees.
- Results do not depend on the addresses that an allocator returns, which helps
  repeatable output.
- A fresh context for each unit test means that nothing carries over between
  tests.
- Rejected: per-kind arrays (many limits, wasted space) and the heap (a failure
  path at every allocation).

**Consequences.**

- The numbers (arena size and limits) are set in the detailed design. I have
  not measured the 0.4 tool and the new figures are not known yet.
- A static array that is mostly untouched costs almost nothing on Linux.

AD-10 Source of the expected results in the generated tests
-----------------------------------------------------------

Status: approved.

**Context.** The generated tests must detect errors in the generated parser
(STK-009). The C generator and the test generator both start from the checked
model, so a misreading in the front end reaches both. The tests must not copy a
mistake of the C generator (SWR-049, SWR-051, SWR-120, SWR-121).

**Decision.**

- The test generator, for the parser and for the layer, reads the checked model
  and nothing else. It never reads the generated C sources and shares no
  behaviour code with the C generator.
- The two generators share the data types of the checked model and the C names
  that the model carries (prefix, field names, constants; SWR-107, SWR-109).
  The names are computed once, in the validator, and have their own unit tests.
  Nothing about behaviour is shared: not the accept and reject decision, not the
  order of reporting (SWR-026), not the stored values, not the defaults.
- The expected results come from a small reference evaluator inside the test
  generator. It takes the model and a command line and returns the expected
  status, fault class and stored values, including for the generated malformed
  lines. It is written from the requirements (SWR-012 to SWR-036), not from the
  C generator, and in a separate pass (D-17).
- The expected values are never adjusted so that a test passes. A failing
  generated test is investigated as a fault of the generator, the parser or the
  evaluator.

**Reasons.**

- A bug in how the C generator reads a rule produces a parser that disagrees
  with the tests, so it is caught and not copied.
- Computing the expected results by an evaluator covers combinations of faults
  and the generated malformed set, which a hand-written list per rule does not.
- Rejected: sharing behaviour code with the C generator (a mistake is copied
  into both) and deriving expected results from the generated C code (circular).

**Consequences.**

- The evaluator is a third reading of the rules, next to the C generator and the
  hand-written golden system tests. That is the intent, and the cost is three
  places to keep right.
- What remains common to both generators is the lexer, the parser, the validator
  and the model. The mitigations of the plan stay: the strongest verification of
  the front end (requirements-based tests and MC/DC), the golden system tests
  that do not use the test generator, and the Markdown reference that a
  reviewer compares with the schema.

AD-11 Repeatable output
-----------------------

Status: approved.

**Context.** The same schema files and cliforge version must give byte-identical
files whatever the working directory, the paths, the time, the environment, the
locale and the host platform (Linux x86-64 and AArch64) (SWR-045, SWR-046,
SWR-047).

**Options.**

- A. Remove each source of variation by coding rules, enforce the rules in CI,
  and test with real outputs.
- B. Test only.
- C. Normalise the text after it is generated.

**Decision.** Option A. The coding rules for the tool are:

1. No clock, environment or randomness in the generation stages. ``time``,
   ``clock``, ``getenv``, ``rand`` and the date and time macros are allowed
   only in ``main``, and never reach a generated file.
2. No locale-dependent function. ``setlocale`` is never called, cliforge uses
   its own ASCII character tests, and strings are compared bytewise.
3. Every collection is in schema order. Where sorting is needed (the errors by
   file and line, SWR-041) the comparison has a tie-breaker, so that no two items
   compare equal, and cliforge uses its own stable sort, not ``qsort``.
4. Nothing is ordered or hashed by pointer value, and no unordered collection is
   used.
5. Bytes are ``unsigned char``. ``char`` is used for text only, because it is
   signed on x86-64 Linux and unsigned on AArch64 Linux with the default
   settings of GCC.
6. The checked model holds no path. A file is identified by its namespace.
7. The writer writes exactly the bytes it is given, in binary mode, with a
   single line feed, from fully initialised buffers.

A check in CI scans the sources of the tool for the forbidden calls outside the
files that may use them. For every golden schema, CI runs cliforge several
times with different working directories, paths, environment variables (``TZ``,
``LANG``, ``LC_ALL``, ``HOME``) and clock, on x86-64 and on AArch64, and
compares all generated files byte by byte.

**Reasons.**

- Each source of variation is removed at its cause, so a rare input or
  environment cannot bring it back.
- A normalising step would hide the cause and could not repair a locale
  dependent character test.
- A test alone finds only the variations that the golden schemas and the
  chosen environments happen to trigger.

**Consequences.**

- The coding rules become part of the detailed design and of the review
  checklist.
- The check by name catches only the obvious cases. The comparison test is the
  proof, and the check is the early warning.
- How an import path is resolved was decided in AD-14: relative to the importing
  file, so the working directory cannot change the result.
- An Arm job is needed in CI. GitHub offers Arm runners, which I believe are free
  for public repositories; this is not yet checked. Emulation with QEMU is the
  fallback.

AD-12 Configuration file through the convenience layer
------------------------------------------------------

Status: approved.

**Context.** STK-028 asks that a program can take its options from a file and
that cliforge generates a template of that file. The parser has no
``<stdio.h>``, no dynamic memory and no global state (D-14, D-19), and a callback
must return normally (AD-06). The layer may use standard input and output
(D-23).

**Options for reading the file.**

- A. A read callback that the caller supplies; the parser reads the text line by
  line in place.
- B. The application reads the file and calls a second parse function.
- C. The parser opens the file itself.
- D. The convenience layer reads the file and passes the result to the parser as
  ordinary command-line elements.

**Decision.** Option D.

- The feature is opt-in in the schema. A schema that does not enable it has no
  such option and the generated files are the same as without the feature.
- When it is enabled, cliforge adds the options ``--config-file`` and ``-C`` as
  an ordinary optional string option, so the help text and the Markdown
  reference list it. A schema that declares an option with either name is a
  schema error. The parser stores the path and does nothing else with it.
- The layer's function reads the file, turns each line into the elements that
  the user could have typed (the option's name, then its value), places them
  in front of the elements of the real command line, and calls the parse
  function once. All value rules, ranges, required options, conflicts, counts
  and the first-error rule of the parser apply to the file without further
  code. The layer needs only a generated list of the option names and whether
  each takes a value.
- A file may not name another file.
- There is no precedence between the file and the command line. They form one
  combined command line, so an option that appears in both places, and is not
  repeatable, is the normal count error. For a repeatable option the values
  from both places together must stay within the maximum count.
- The layer's error callback maps an element that came from the file back to the
  file name and the line number. The parser's error structure does not change.
- A schema that enables the configuration file, run without ``--posix-layer``,
  is rejected by cliforge, because an option that does nothing would be a trap.
- Users who cannot use the layer cannot use the configuration file in v1. The
  limitations document says so (SWR-128).

**Reasons.**

- The parser and its interface (ARC-001, ARC-002, AD-07, SWR-036) stay as they
  are, which keeps the promise of STK-017 smaller and the core free of file
  access.
- Silent override of one source by the other is the worse choice in a safety
  context; a conflict is an error the user sees. A script that needs another
  value edits the file.
- Allowing the command line to override the file would need the layer to
  understand the whole command-line syntax, which duplicates the parser and is
  risky.
- Rejected: a read callback (A), which changes the core's interface and has the
  parser write into the caller's buffer; a second parse function (B), which
  every application would have to use correctly; file access in the parser (C),
  which breaks D-19.

**Consequences.**

- The tests and the report of the layer cover the configuration file (STK-030,
  STK-031).
- A user with another way to read a file, such as a file system of an RTOS or a
  configuration block in flash, cannot use the feature in v1. The file format
  and the template are documented, so a later release could offer the
  conversion on its own.
- The layer allocates the array of pointers that it builds, which the layer may
  do (D-23). Who frees it is part of the layer's design.
- The file format, the template and the schema grammar for the setting are the
  next decisions.

AD-13 Format and template of the configuration file
---------------------------------------------------

Status: approved.

**Context.** AD-12 puts the reading of the file in the convenience layer, which
passes its settings to the parser as ordinary command-line elements, with no
precedence between the file and the command line.

**Decision: the format.**

- One setting per line, ``name = value``. The name is the long name as on the
  command line, without the leading ``--``. An imported option uses its
  namespace (``net.port = 80``). Case matters.
- Blank lines are ignored. A comment is a line whose first non-blank character
  is ``#``. There is no comment after a value, so a ``#`` inside a value
  belongs to the value.
- Spaces around ``=`` and at the end of the line are removed. The value is the
  rest of the line, as it is, with no quoting or escaping in v1. A string value
  cannot start or end with a space or contain a line feed; the limitations
  document says so.
- A line feed, or a carriage return and a line feed, ends a line. A NUL byte in
  the file is an error.
- A flag is written as the bare name. A flag with ``= value`` is the error of
  SWR-029. A repeatable option is written on several lines. An empty value is
  an empty string, which the parser accepts or rejects by its normal rules.
- The file holds options only. Positional parameters, short names, ``help``,
  ``config-file`` and ``C`` are not allowed in it; a line that names one is an
  error with its line number.
- The layer turns ``name = value`` into ``--name`` followed by ``value`` as the
  next element, which the parser takes as the value even if it starts with a
  hyphen (SWR-027).

**Decision: the template.**

- The file name is an optional schema setting. If it is absent, the name is
  ``<prefix>.conf``. A given name is a plain file name without a path
  separator, within a documented length, and different from the other
  generated files; otherwise it is a schema error.
- The content follows the schema order. A header comment gives the cliforge
  version, and no date, path or host name (SWR-047). For each option it gives
  the help text as comments, a comment line with the type, the range or the
  choices, and "required" where it is.
- Every default is shown commented out, in the normalised form of the Markdown
  reference (SWR-084): ``# name = default``; a flag as ``# name``; a required
  option as ``# name =`` with no value; a repeatable option as one ``# name = value`` line
  per default value, or a single ``# name =`` with no value if it has no default list.
- A generated test loads the template unchanged through the layer, with the
  required options given on the command line, and checks that the result equals
  the defaults.

**Reasons.**

- Every line in the file counts as given on the command line, because there is
  no precedence. An active default line would record the option as present
  (SWR-036), would make two conflicting options with defaults invalid as soon as
  the template is loaded, and would forbid giving the same option on the command
  line. Commented defaults avoid all three, and the template loaded unchanged
  gives exactly the defaults.
- A script uncomments or sets the lines it wants, for example with one
  substitution per option.

**Consequences.**

- The grammar document gets a setting that enables the file and one for the
  template name.
- Schema errors: a bad template name, or either setting declared in an imported
  file.
- Requirements for the format, the layer's use of the file, the template and
  their tests are drafted next.

AD-14 Resolution of import paths
--------------------------------

Status: approved.

**Context.** SWR-040 makes a missing or unreadable import, an import cycle and a
duplicate namespace schema errors. SWR-039 forbids an imported file that imports
further files, so there is no chain of imports. The output must not depend on
the working directory or on any path (SWR-046, AD-11), and the checked model
holds no path.

**Decision.**

- The path of an import is resolved relative to the directory of the file that
  contains the import, by joining the two as text. cliforge does not canonicalise
  the result (no ``realpath``) and does not search any other directory. A
  file imported as ``common/net.cf`` by ``schemas/app.cf`` is opened as
  ``schemas/common/net.cf``. If the top-level file is given as ``app.cf``, its
  directory is empty.
- The separator is ``/``. A backslash is an ordinary character, because the v1
  hosts are Linux (D-10).
- A path component ``..`` is allowed. An absolute path is a schema error. An
  empty path, a path longer than the documented limit (SWR-044) and a path that
  names a directory are schema errors.
- An imported file that does not exist or cannot be read is a schema import
  error, reported with the file and line of the ``import`` that names it, with
  exit status 1. Status 3 is for the top-level schema file and the output
  directory.
- cliforge has no option for a search path.

**Reasons.**

- Resolving relative to the importing file gives the same result from any
  working directory, which SWR-046 needs.
- ``..`` is needed for the purpose of STK-015: several components that share
  definitions in a directory of their own.
- An absolute path ties a schema to one machine, and could name any file on the
  host and bring a piece of it into an error message.
- Not canonicalising avoids a call that depends on the file system. Two
  imports of one file under different namespaces are allowed, so cliforge never
  has to decide whether two paths name the same file.
- A search path could change the result between two runs of the same schema and
  is a second rule to explain and to test.
- Rejected: resolution relative to the working directory (the same schema
  fails or differs when built from another directory).

**Consequences.**

- Since nesting is not allowed, an import cycle can only be a file that imports
  itself, and that is already an imported file that imports; SWR-040 stays
  testable with it.
- Requirements: a new SWR for the path rules, a change to SWR-040 for an
  unreadable import and a change to SWR-103, so that status 3 is for the
  top-level schema file.
- The test of SWR-046 gets a schema with imports that is built from different
  working directories and with different spellings of the same path.

AD-15 Format of the schema file
-------------------------------

Status: approved.

**Context.** D-21 makes the schema grammar a design document. The reader of the
schema is a part of cliforge that must be verified (SWR-038, SWR-043,
SWR-044), and a schema that worked must keep working within a major version
(STK-017). The user who reviews and approves the grammar must be able to explain
every rule of it (D-17). The features that D-19 leaves for later will add keys
and constructs to the schema.

**Options.**

- A. A syntax of our own, in the style of 0.4 and trimmed to v1. Every rule is
  ours and is written in the grammar document.
- B. A subset of TOML 1.0 (written as a decision first, then withdrawn). The
  format is a standard and editors read it, but a reader has to know TOML and
  then the list of constructs that cliforge rejects, and the user has to follow
  future versions of TOML.
- C. JSON. No comments, and hard to write by hand.
- D. YAML. A very large specification, and implicit typing that surprises the
  user.

**Decision.** Option A.

- The schema file has the extension ``.cf``.
- The syntax is line-based: one statement on each line, blocks in braces that do
  not nest, one ``key = value`` entry on each line of a block.
- Names are written without quotes, texts and short names with quotes. A comment
  starts with ``#``, as in the template of the configuration file (SWR-132).
- cliforge reads the file with a reader of its own, written for this grammar and
  nothing else, which needs no memory beyond the arena (AD-09).
- A schema starts with a version line, ``schema cliforge v1``. A later major
  version changes the line, and the reader of a version rejects the other.

**Reasons.**

- There is one source of rules, the grammar document, and no other standard to
  learn or to follow. The user can read the whole grammar and explain it.
- The grammar is small and has no case that TOML allows and cliforge refuses, so
  there is no list of exceptions to keep correct.
- A later feature changes this grammar in a release that we control and test.

**Consequences.**

- No editor knows the format. A syntax definition for editors is possible later
  and is not part of v1.
- The reader has no public test suite. The test cases of the reader are written
  from the grammar document (SWR-043 asks for malformed and mutated files).
- The grammar document describes the lexical rules, the structure and the keys of
  each block. Section 1 and section 2 of it are written for this decision.
