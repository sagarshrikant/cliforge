Software Requirement Specifications (draft)
===========================================

This document covers the software requirement specifications.

.. swr:: No dynamic memory functions
   :id: SWR-001
   :status: approved
   :satisfies: STK-003

   The generated ``cmdline.c`` and ``cmdline.h`` shall not call any dynamic
   memory function: ``malloc``, ``calloc``, ``realloc``, ``free``,
   ``aligned_alloc``, ``reallocarray``, ``posix_memalign``, ``strdup``,
   ``strndup``, ``asprintf``, ``vasprintf``, ``getline`` or ``getdelim``.

   Memory that a C library function allocates internally for its own use, for
   example inside ``printf``, is not covered.

.. swr:: No run-time-sized stack allocation
   :id: SWR-002
   :status: approved
   :satisfies: STK-003

   The generated ``cmdline.c`` and ``cmdline.h`` shall not call ``alloca`` and
   shall not declare a variable-length array.

.. swr:: No mutable static storage
   :id: SWR-003
   :status: approved
   :satisfies: STK-019

   The generated ``cmdline.c`` and ``cmdline.h`` shall not define any object
   with static storage duration unless it is ``const``-qualified.

.. swr:: Warning-free compilation of the generated sources
   :id: SWR-004
   :status: approved
   :satisfies: STK-002

   The generated ``cmdline.c`` and ``cmdline.h`` shall compile with GCC without
   any diagnostic, once for each of ``-std=c89``, ``-std=c99`` and
   ``-std=c11``, with ``-Wall -Wextra -Wpedantic -Werror``.

.. swr:: Generated tests pass under each C standard
   :id: SWR-005
   :status: approved
   :satisfies: STK-002

   The generated tests shall pass when the generated ``cmdline.c`` is compiled
   with GCC once for each of ``-std=c89``, ``-std=c99`` and ``-std=c11`` and
   linked with the generated tests, which are compiled as C99 or newer.

.. swr:: Warning-free compilation of the generated tests
   :id: SWR-006
   :status: approved
   :satisfies: STK-002

   The generated tests shall compile with GCC without any diagnostic, once for
   each of ``-std=c99`` and ``-std=c11``, with ``-Wall -Wextra -Wpedantic
   -Werror``. The cmocka headers are treated as system headers.

.. swr:: MISRA check of the generated sources
   :id: SWR-007
   :status: approved
   :satisfies: STK-004

   The generated ``cmdline.c`` and ``cmdline.h`` shall produce no violation in
   the kit's MISRA check other than the deviations listed in the deviation
   record. The kit's MISRA check is cppcheck with its MISRA add-on, applied to
   the MISRA C:2012 rules that the add-on covers.

.. swr:: MISRA deviation record
   :id: SWR-008
   :status: approved
   :satisfies: STK-004

   Each cliforge release shall ship a deviation record that lists, for every
   MISRA deviation in the code it generates, the rule number, the code pattern
   where the deviation occurs and its justification.

.. swr:: No deviation from mandatory MISRA rules
   :id: SWR-009
   :status: approved
   :satisfies: STK-004

   The generated ``cmdline.c`` and ``cmdline.h`` shall not deviate from any
   rule that MISRA C:2023 classifies as mandatory.

.. swr:: Rules not covered by the MISRA check
   :id: SWR-010
   :status: approved
   :satisfies: STK-004

   The kit shall list in its evidence report every MISRA C:2023 rule that its
   MISRA check does not cover, and shall state for each that it is checked by
   review.

.. swr:: Review record for the uncovered MISRA rules
   :id: SWR-011
   :status: approved
   :satisfies: STK-004

   Each cliforge release shall ship, for every rule on the list required by
   SWR-010, a review record with the reviewer, the date and the outcome. A
   record from an earlier release may be carried forward only if the golden
   regression output is byte-identical to the output that was reviewed.

.. swr:: Rejection of invalid command lines
   :id: SWR-012
   :status: approved
   :satisfies: STK-005

   The generated parser shall reject a command line that contains an option the
   schema does not define, an option without a value that it requires, a value
   that cannot be converted to the option's type, or an argument the schema
   does not accept.

.. swr:: Defined return code for each fault class
   :id: SWR-013
   :status: approved
   :satisfies: STK-005

   The generated parse function shall return zero for a valid command line and,
   for an invalid one, a non-zero code that is specific to the class of fault
   and is defined as a named constant in ``cmdline.h``.

.. swr:: Error delivery through a callback
   :id: SWR-014
   :status: approved
   :satisfies: STK-005

   When the generated parser rejects a command line, it shall pass an error
   message to the callback supplied by the caller. It shall not write to any
   stream or file. If the caller supplies no callback, the parser shall still
   reject the command line and return the code.

.. swr:: Content of the error message
   :id: SWR-015
   :status: approved
   :satisfies: STK-005

   The message that the generated parser passes to the callback shall give the
   command line element that caused the rejection, exactly as it was written,
   and a reason text that is specific to the class of fault. For a fault in an
   option's value, it shall also give the option the value belongs to. For a
   conflict or a dependency, it shall also give the name of the other option
   involved.

.. swr:: No undefined behaviour on any command line
   :id: SWR-016
   :status: approved
   :satisfies: STK-005

   The generated parser shall not exhibit undefined behaviour for any command
   line. When the generated tests and a generated set of malformed command lines
   that covers each fault class run against the parser built with GCC's address
   and undefined-behaviour sanitizers, no sanitizer shall report an error.

.. swr:: Integer option values
   :id: SWR-017
   :status: approved
   :satisfies: STK-006

   The generated parser shall accept an integer option value only if it is an
   optional sign followed by decimal digits, or ``0x`` followed by hexadecimal
   digits, and its value lies within the range of the option's integer type. It
   shall reject every other value, including an empty value, a value with
   trailing characters and a value outside the range of the type.

.. swr:: Boolean option values
   :id: SWR-018
   :status: approved
   :satisfies: STK-006

   The generated parser shall accept a boolean option value only if it is
   exactly ``true``, ``false``, ``1`` or ``0``, and shall reject every other
   value, including an empty value and a value that differs only in letter case.

.. swr:: Range of an integer option
   :id: SWR-019
   :status: approved
   :satisfies: STK-006

   For an integer option whose schema declares a minimum, a maximum or both, the
   generated parser shall accept a valid integer value that is equal to a bound
   or between the bounds, and shall reject a value below the minimum or above
   the maximum.

.. swr:: Choice option values
   :id: SWR-020
   :status: approved
   :satisfies: STK-006

   For an option of a choice type, the generated parser shall accept a value
   only if it is exactly one of the values the schema declares for that type,
   and shall reject every other value, including an empty value, a value that
   differs only in letter case and a prefix of a declared value.

.. swr:: Required options
   :id: SWR-021
   :status: approved
   :satisfies: STK-006

   For an option that the schema declares as required, the generated parser
   shall reject a command line on which the option does not appear under any of
   its names.

.. swr:: Count of an option
   :id: SWR-022
   :status: approved
   :satisfies: STK-006

   The generated parser shall reject a command line on which an option appears
   more often than its maximum count or, for a repeatable option with a minimum
   count, less often than that minimum. An option that the schema does not
   declare repeatable has a maximum count of one.

.. swr:: Conflicting options
   :id: SWR-023
   :status: approved
   :satisfies: STK-006

   For two options that the schema declares as conflicting, the generated parser
   shall reject a command line on which both appear, in either order.

.. swr:: Option dependencies
   :id: SWR-024
   :status: approved
   :satisfies: STK-006

   For an option that the schema declares as depending on another option, the
   generated parser shall reject a command line on which the option appears and
   the other option does not.

.. swr:: String option length
   :id: SWR-025
   :status: approved
   :satisfies: STK-006

   For a string option, the generated parser shall reject a value that is
   shorter than the option's minimum length or longer than its maximum length,
   counted in bytes without the terminating null character, and shall never
   truncate a value.

.. swr:: Order in which violations are reported
   :id: SWR-026
   :status: approved
   :satisfies: STK-006

   When a command line breaks more than one rule, the generated parser shall
   report the first violation in this order. First come the faults in the
   command line elements, taken from left to right. If there are none, then a
   missing required option or too few occurrences of an option, then a
   conflict, then a dependency, each in the order in which the schema declares
   the options concerned.

.. swr:: Long option syntax
   :id: SWR-027
   :status: approved
   :satisfies: STK-001

   For an option that takes a value, the generated parser shall accept the long
   name followed by the value as the next element (``--name value``) and the
   long name followed by ``=`` and the value in one element (``--name=value``),
   and both forms shall give the same result. In the first form the next element
   is the value even if it starts with a hyphen. In the second form the value is
   everything after the first ``=``. A long name must match exactly; an
   abbreviation is an unknown option.

.. swr:: Short option syntax
   :id: SWR-028
   :status: approved
   :satisfies: STK-001

   For an option that has a short name and takes a value, the generated parser
   shall accept the short name followed by the value as the next element
   (``-p value``) and the short name followed by the value in the same element
   (``-pvalue``), and both forms shall give the same result. In the first form
   the next element is the value even if it starts with a hyphen. In the second
   form the value is everything after the short name, including a leading
   ``=``.

.. swr:: Flag options
   :id: SWR-029
   :status: approved
   :satisfies: STK-001

   An option that the schema declares as a flag shall take no value. The
   generated parser shall set the flag when its long name (``--name``) or its
   short name (``-f``) appears, and shall reject a flag that is given a value
   (``--name=value``).

.. swr:: Combined short options
   :id: SWR-030
   :status: approved
   :satisfies: STK-001

   The generated parser shall accept several short options in one element
   (``-abc``) and give the same result as for the options given as separate
   elements. The element is read from left to right: a flag is followed by the
   next short option, and an option that takes a value takes the rest of the
   element as its value, or the next element if nothing follows it.

.. swr:: End of options
   :id: SWR-031
   :status: approved
   :satisfies: STK-001

   The generated parser shall read an element that is exactly ``--`` as the end
   of the options. The element itself is neither an option nor a positional
   argument, and every element after it, including another ``--``, is a
   positional argument even if it starts with a hyphen.

.. swr:: Positional arguments
   :id: SWR-032
   :status: approved
   :satisfies: STK-001

   The generated parser shall assign the positional arguments, meaning the
   elements that are neither options nor option values, to the positional
   parameters declared in the schema, in declaration order, one element to each.
   Only the last positional parameter may be repeatable, and it then takes all
   remaining positional arguments. A lone ``-`` is a positional argument. A
   positional argument may appear anywhere on the command line, before, between
   or after options. Each positional argument is checked with the same value
   rules as an option value of the same type.

.. swr:: Acceptance of valid command lines
   :id: SWR-033
   :status: approved
   :satisfies: STK-001

   The generated parser shall accept every command line that follows the syntax
   of SWR-027 to SWR-032 and SWR-078 and breaks no rule of the schema, and shall
   not report an error for it.

.. swr:: Storage of accepted values
   :id: SWR-034
   :status: approved
   :satisfies: STK-001

   For every option and positional argument that appears on an accepted command
   line, the generated parser shall store its value in the structure the caller
   provides, in a field whose C type can hold every value of the schema type,
   exactly as given: an integer as its number, a boolean as a truth value, a
   choice as its named constant, and a string as a pointer to the value inside
   the caller's argument vector. A repeatable option shall be stored as an array
   of its values in the order given, together with the number of values.

.. swr:: Values of options that do not appear
   :id: SWR-035
   :status: approved
   :satisfies: STK-001

   For an option that does not appear on an accepted command line, the
   generated parser shall store the option's default value in the caller's
   structure, in the same form as a value given on the command line. For a
   repeatable option, the default is a list of values, possibly empty, and the
   parser shall store those values in order together with their count.

.. swr:: Presence of options
   :id: SWR-036
   :status: approved
   :satisfies: STK-001

   The generated parser shall record in the caller's structure, for every option
   and positional parameter, whether it appeared on the command line, separately
   from its value.

.. swr:: Generation of the parser sources
   :id: SWR-037
   :status: approved
   :satisfies: STK-001

   Given a valid schema file and an output directory, cliforge shall write the
   parser source ``cmdline.c`` and the header ``cmdline.h`` into that directory
   and shall return success.

.. swr:: Schema syntax errors
   :id: SWR-038
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema file whose text does not conform to the v1
   schema grammar, including an unknown keyword, a missing or misplaced
   delimiter and an unterminated string.

.. swr:: Schema rule errors
   :id: SWR-039
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema that contains any of the following:

   * a repeatable option without a maximum count, or with a minimum count above
     its maximum count;
   * a string option without a maximum length, or with a minimum length above
     its maximum length;
   * a minimum above the maximum of an option, or a bound outside the range of
     the option's type;
   * two choices with the same name in one choice type;
   * two options with the same long name or the same short name, or a short name
     that is not a single character;
   * an option that is required and also has a default;
   * an option that is not required, not repeatable and has no declared default,
     a flag included;
   * a repeatable option that is not required and declares no default list;
   * a default value, or a default list, that breaks the option's own rules;
   * a flag whose default is true;
   * a conflict or a dependency that names an option the schema does not
     declare, an option that conflicts with or depends on itself, or two options
     of which one both conflicts with and depends on the other;
   * a repeatable positional parameter that is not the last one;
   * an imported file that imports further files, declares a positional
     parameter or declares a short name;
   * a namespace name, or a name of a top-level option, that contains a period;
   * an option or a positional parameter without a help text;
   * an option whose long name is ``help`` or whose short name is ``h``.

   The rules of this list about the required, default, count, bounds and length
   of an option apply in the same way to a positional parameter.

.. swr:: Schema import errors
   :id: SWR-040
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema whose imports cannot be resolved: an imported
   file that does not exist or cannot be read, an import cycle, and two imports
   in one schema with the same namespace name. An error for an imported file
   shall be reported with the file and the line of the import that names it, and
   shall give the exit status 1.

.. swr:: Schema error report
   :id: SWR-041
   :status: approved
   :satisfies: STK-007

   cliforge shall report every error it finds in a schema, up to a documented
   limit on the number of errors, on the standard error stream, each with the
   name of the file, the line number and a reason that is specific to the class
   of error, ordered by file name and then by line number. If it finds more
   errors than the limit, it shall report those up to the limit and state that
   further errors exist.

.. swr:: No output on schema error
   :id: SWR-042
   :status: approved
   :satisfies: STK-007

   When cliforge finds at least one error in a schema, it shall create no file
   in the output directory, shall not change or delete any file already there,
   and shall return a failure status.

.. swr:: Robust schema reading
   :id: SWR-043
   :status: approved
   :satisfies: STK-007

   cliforge shall read any input file without undefined behaviour and shall end
   every run within 10 seconds, with a generated output or with an error report.
   When cliforge is built with GCC's address and undefined-behaviour sanitizers
   and reads the invalid schemas of SWR-038 to SWR-040 and files made from them
   by systematic mutation, no sanitizer shall report an error and every run
   shall end within that time.

.. swr:: Schema size limits
   :id: SWR-044
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema that exceeds a documented size limit, and the
   error report shall name the limit that was exceeded.

.. swr:: Repeatable output
   :id: SWR-045
   :status: approved
   :satisfies: STK-008

   For the same schema files and the same cliforge version, cliforge shall write
   byte-identical files in every run, for every file it generates.

.. swr:: Output independent of the environment
   :id: SWR-046
   :status: approved
   :satisfies: STK-008

   For the same schema files and the same cliforge version, cliforge shall write
   byte-identical files whatever the working directory, the paths of the schema
   files and of the output directory, the date and time, the environment
   variables and the locale are, and on each supported host platform (Linux
   x86-64 and Linux AArch64).

.. swr:: No unstable content in generated files
   :id: SWR-047
   :status: approved
   :satisfies: STK-008

   The files that cliforge generates shall contain no date or time, no file
   path, no host name or user name, and no other text that depends on where or
   when they were generated. They shall use a single line feed as the line
   ending and be encoded as UTF-8 without a byte order mark.

.. swr:: Generation of the test sources
   :id: SWR-048
   :status: approved
   :satisfies: STK-009

   Given a valid schema file and an output directory, cliforge shall also write
   the test sources for the generated parser into that directory, so that they
   can be built together with ``cmdline.c`` and ``cmdline.h``.

.. swr:: Generated tests cover every schema rule
   :id: SWR-049
   :status: approved
   :satisfies: STK-009

   For every rule that the schema declares for an option or a positional
   parameter, the generated tests shall contain at least one test with a command
   line that satisfies the rule and is accepted and, where the rule can be
   broken, at least one test with a command line that breaks it and is rejected
   with the fault class of that rule. For a rule with a bound, the tests shall
   include the values on each bound and one step beyond it. The tests shall also
   exercise each way of writing an option that SWR-027 to SWR-032 and SWR-078
   allow.

.. swr:: Identifiers of generated tests
   :id: SWR-050
   :status: approved
   :satisfies: STK-009

   Every generated test shall have a name that contains its identifier
   ``GT-<option>-<rule>-<nn>``, which gives the option or positional parameter,
   the rule it checks and the case number. cliforge shall also write a trace
   table that gives, for each identifier, the rule and the identifier of the
   cliforge requirement that defines that rule.

.. swr:: Generated tests detect faults in the generated parser
   :id: SWR-051
   :status: approved
   :satisfies: STK-009

   When any single fault from the fault catalogue is introduced into the parser
   that cliforge generates for a golden schema, at least one generated test
   shall fail. A fault that does not change the behaviour of the parser is
   excluded and is listed with its reason.

.. swr:: Generated tests are plain C
   :id: SWR-052
   :status: approved
   :satisfies: STK-010

   The generated tests shall be written in C99 using only cmocka 2.x and the
   standard C library, with no compiler extension, so that any C99 compiler can
   build them and any coverage tool can instrument them.

.. swr:: Coverage reached by the generated tests
   :id: SWR-053
   :status: approved
   :satisfies: STK-010

   For each golden schema, the generated tests shall reach 100 percent
   statement coverage, 100 percent branch coverage and 100 percent MC/DC
   coverage of ``cmdline.c``, measured with GCC 14 or newer on the C11 build,
   except for code that is listed as unreachable together with the reason.

.. swr:: One run produces the evidence report
   :id: SWR-054
   :status: approved
   :satisfies: STK-011

   One run of the kit command on a generated parser shall build the parser and
   the generated tests, run the tests, measure the coverage, run the MISRA
   check and write the evidence report, with no manual step in between. The kit
   shall return success only if every generated test passes, every rule of the
   schema has at least one test, the MISRA check shows no violation that is not
   in the deviation record, and the statement and branch coverage reach their
   target.

.. swr:: Test results in the evidence report
   :id: SWR-055
   :status: approved
   :satisfies: STK-011

   The evidence report shall list every generated test by its identifier with
   its result, passed, failed or skipped, and the number of tests in each state.
   An identifier from the trace table that did not run shall be listed as not
   run.

.. swr:: Coverage in the evidence report
   :id: SWR-056
   :status: approved
   :satisfies: STK-011

   The evidence report shall give the statement, branch and MC/DC coverage of
   ``cmdline.c`` reached by the generated tests, as percentages and as counts,
   and shall list every statement, branch and condition that is not covered,
   and the code listed as unreachable with its reason. If the compiler cannot
   measure MC/DC, the report shall state that MC/DC was not measured and name
   the compiler version.

.. swr:: MISRA check in the evidence report
   :id: SWR-057
   :status: approved
   :satisfies: STK-011

   The evidence report shall list every finding of the MISRA check with its rule
   number and location and state whether it is in the deviation record. It shall
   name the checker, its version and the rule set it applied. It shall also give
   the list of rules that the check does not cover, as required by SWR-010, with
   the review record of each rule, as required by SWR-011.

.. swr:: Traceability in the evidence report
   :id: SWR-058
   :status: approved
   :satisfies: STK-011

   The evidence report shall contain a table that gives, for every rule of the
   schema, the identifiers of the generated tests that check it, the cliforge
   requirement that defines the rule, and the result of each test. A rule that
   has no test shall be listed as having no test, and a generated test that
   belongs to no rule of the schema shall be listed as such.

.. swr:: Fault detection in the evidence report
   :id: SWR-059
   :status: approved
   :satisfies: STK-011

   When the user requests it, the kit shall apply the fault catalogue to the
   parser generated for the user's schema, and the evidence report shall give
   for each fault whether a test detected it and which test did, and the number
   of faults detected and not detected. If the run was not requested, the report
   shall state that fault detection was not run.

.. swr:: Evidence report format
   :id: SWR-060
   :status: approved
   :satisfies: STK-011

   The kit shall write the evidence report as a Markdown file and as a JSON file
   with the same content. The JSON file shall state the version of its
   structure, and the structure shall be documented.

.. swr:: Kit container image
   :id: SWR-061
   :status: approved
   :satisfies: STK-012

   The kit shall provide a container image that contains every tool the kit
   needs at a pinned version, and that runs without root privileges under Docker
   and under Podman, including their rootless modes.

.. swr:: Native kit setup
   :id: SWR-062
   :status: approved
   :satisfies: STK-012

   For machines where containers are not allowed, the kit shall provide a list
   of the tools it needs with their exact versions and a setup script that
   installs them, builds cmocka 2.x from the pinned source, and verifies that
   every tool is present at the listed version, stopping with an error if one
   is missing or differs.

.. swr:: Same kit commands in both modes
   :id: SWR-063
   :status: approved
   :satisfies: STK-012

   Every kit command shall have the same name, options and arguments in the
   container and in the native setup. The container shall be selected by a
   wrapper command or an environment setting, not by a different command line.

.. swr:: Same results in both modes
   :id: SWR-064
   :status: approved
   :satisfies: STK-012

   When the container and the native setup use the same versions of all tools,
   the evidence reports for the same schema shall be identical in everything
   except the date, the host name and the mode, container or native.

.. swr:: Run the kit with the user's toolchain
   :id: SWR-065
   :status: approved
   :satisfies: STK-013

   The kit shall accept a toolchain file that names the user's compiler, C
   library and flags, and shall build and run the generated parser and tests
   with them without changing any generated file. The test programs shall run on
   the kit's machine or under an emulator that the toolchain file names.

.. swr:: Toolchain recorded in the evidence report
   :id: SWR-066
   :status: approved
   :satisfies: STK-020

   The evidence report shall record the toolchain it was produced with: the
   compiler and its version, the C standard of each build, the C library and its
   version, all compiler and linker flags, the versions of the other kit tools,
   the version of cliforge and of the kit, the operating system and the
   processor architecture, and the mode, container or native, with the image
   identifier for a container.

.. swr:: Recorded toolchain values are read from the tools
   :id: SWR-067
   :status: approved
   :satisfies: STK-020

   The kit shall obtain each recorded toolchain value by querying the tool or
   the build actually used, for example the version output of the compiler and
   the flags in the compile commands, and not from the text of a configuration
   file. A value that cannot be queried may be declared in the toolchain file,
   and the report shall then mark it as declared and not verified.

.. swr:: Intended-use document
   :id: SWR-068
   :status: approved
   :satisfies: STK-014

   Each cliforge release shall ship an intended-use document that states what
   cliforge does, its inputs and outputs, the roles of the generator, the
   generated tests and the kit in a development process, and the tool use cases
   that a user needs in order to classify cliforge.

.. swr:: Limitations document
   :id: SWR-069
   :status: approved
   :satisfies: STK-014

   Each cliforge release shall ship a limitations document that lists every
   limitation of cliforge, of the generated code, of the generated tests and of
   the kit that a user needs to know when classifying cliforge, and that gives
   for each limitation the decision or requirement it comes from.

.. swr:: Review of classification claims
   :id: SWR-070
   :status: approved
   :satisfies: STK-014

   Before each cliforge release, every claim about tool classification in the
   intended-use document, the limitations document and the classification
   starting point shall be reviewed against the text of the standard it names,
   and a review record shall give for each claim the reviewer, the date, the
   standard with its edition, the clause and the outcome. A record from an
   earlier release may be carried forward only if the claim text and the
   edition are unchanged.

.. swr:: Known-issues entry
   :id: SWR-071
   :status: approved
   :satisfies: STK-021

   Every entry of the known-issues list shall give an identifier, a description
   of the bug, the cliforge versions in which it occurs, the schema constructs
   or conditions under which it occurs, how it affects the generated code, a
   workaround or the statement that there is none, and the version that fixes it
   or the statement that it is not fixed.

.. swr:: Known-issues list is complete at release
   :id: SWR-072
   :status: approved
   :satisfies: STK-021

   A cliforge release shall not be published unless every bug that the issue
   tracker labels as affecting generated code has an entry in the known-issues
   list, whether it is open or fixed, and every entry refers to its issue.

.. swr:: Known-issues list publication
   :id: SWR-073
   :status: approved
   :satisfies: STK-021

   The known-issues list shall be published with each cliforge release in
   Markdown and in JSON, at a location that does not change between releases,
   and shall also be shipped inside the kit. Each copy shall state the release
   and the date it was made, and the JSON shall state the version of its
   structure.

.. swr:: Classification templates
   :id: SWR-074
   :status: approved
   :satisfies: STK-024

   Each cliforge release shall ship one template for each of ISO 26262-8,
   IEC 61508-3 and DO-178C / DO-330. Each template shall list the claims that
   the standard's tool classification asks for, in the order of the standard's
   clauses, and shall leave the answer and the justification of each claim to
   the user.

.. swr:: Evidence pointers in the templates
   :id: SWR-075
   :status: approved
   :satisfies: STK-024

   For every claim in the classification templates, the template shall name the
   cliforge evidence that supports it, as a section of the evidence report, a
   requirement or a document, and every name shall refer to an item that exists
   in the release. A claim for which cliforge provides no evidence shall say so.

.. swr:: Boundary statement in the templates
   :id: SWR-076
   :status: approved
   :satisfies: STK-024

   Every classification template shall state at its start that the
   classification is the decision of the user and the user's safety team, and
   that cliforge is not certified or qualified under the standard the template
   names.

.. swr:: Schema imports
   :id: SWR-077
   :status: approved
   :satisfies: STK-015

   A top-level schema shall be able to import other schema files, each under a
   namespace name that the top-level schema gives it. The options of an imported
   file shall then be options of the generated parser, under that namespace. An
   imported file cannot import further files, and cannot declare positional
   parameters.

.. swr:: Names of imported options
   :id: SWR-078
   :status: approved
   :satisfies: STK-015

   An option of an imported file shall be written on the command line with its
   namespace and a period before its long name, for example ``--net.port``, in
   the forms of SWR-027, and shall not be accepted without the namespace. An
   option of an imported file has no short name.

.. swr:: Rules of imported files
   :id: SWR-079
   :status: approved
   :satisfies: STK-015

   The rules that an imported file declares for its options, namely type, range,
   choices, required, count, conflicts, dependencies, string length and
   defaults, shall apply in the generated parser exactly as they would in a
   top-level schema. For the order of reporting in SWR-026, the options are
   ordered as the top-level schema declares them, then those of each imported
   file in the order of the imports, each in the file's own order.

.. swr:: Conflicts and dependencies across imports
   :id: SWR-080
   :status: approved
   :satisfies: STK-015

   A conflict or a dependency in the top-level schema may name an option of an
   imported file by its namespace and long name, and the generated parser shall
   enforce it as it enforces a conflict or a dependency between two top-level
   options. A conflict or a dependency in an imported file may name only options
   of that file.

.. swr:: Storage of imported option values
   :id: SWR-081
   :status: approved
   :satisfies: STK-015

   The generated parser shall store the value of an imported option, and the
   record of whether it appeared, in a part of the caller's structure that
   belongs to its namespace, separate from the top-level options and from every
   other namespace, so that two imported files may declare options of the same
   name.

.. swr:: Generation of the Markdown reference
   :id: SWR-082
   :status: approved
   :satisfies: STK-016

   Given a valid schema file and an output directory, cliforge shall also write
   the Markdown reference ``cmdline.md`` into that directory. It shall be one
   reference for the whole command line, including the options of imported files
   under their namespaces.

.. swr:: Content of the Markdown reference
   :id: SWR-083
   :status: approved
   :satisfies: STK-016

   The Markdown reference shall list every option and every positional parameter
   of the command line, including those of imported files, and for each of them
   its names, its type, its default, whether it is required, how often it may
   appear, the help text the schema gives it, and every rule that the checked
   model holds for it. Each rule shall carry the identifier ``<option>-<rule>``
   that the generated tests use in their identifiers.

.. swr:: Normalised form in the Markdown reference
   :id: SWR-084
   :status: approved
   :satisfies: STK-016

   The Markdown reference shall show each value and rule in the normalised form
   that the checked model holds, and not in the text of the schema: numbers in
   decimal, ranges with both bounds written out, counts as a minimum and a
   maximum, a default as it is stored, a choice type as its complete list, and
   every name in full, including its namespace.

.. swr:: Help request
   :id: SWR-085
   :status: approved
   :satisfies: STK-025

   When an element of the command line is ``--help`` or ``-h`` and is not the
   value of an option, the generated parser shall stop reading the command line,
   deliver the help text to the caller through a callback, record in the
   caller's structure that help was requested, and return zero, without checking
   the rules that need the whole command line.

.. swr:: Content of the help text
   :id: SWR-086
   :status: approved
   :satisfies: STK-025

   The help text shall give a usage line, and for every option and positional
   parameter of the command line, including those of imported files, its names,
   its value type, its range or its choices if it has them, its default if it
   has one, whether it is required, and the help text the schema gives it.

.. swr:: Help text agrees with the Markdown reference
   :id: SWR-087
   :status: approved
   :satisfies: STK-025

   Every fact that the help text gives about an option or a positional parameter
   shall be the same as the fact the Markdown reference gives about it for the
   same schema.

.. swr:: Schemas keep working within a major version
   :id: SWR-088
   :status: approved
   :satisfies: STK-017

   For every schema that a cliforge release accepted, every later release of the
   same major version shall accept it, except where the schema is invalid
   because of a bug that the later release fixes and that is listed in the
   known-issues list and in the changelog.

.. swr:: Generated parsers behave the same within a major version
   :id: SWR-089
   :status: approved
   :satisfies: STK-017

   For a schema accepted by two releases of the same major version, the parsers
   they generate shall give the same result for every command line: the same
   decision to accept or reject, the same return code, the same values and
   presence records stored, and the same fault class and offending element
   reported, except where a documented bug fix changes the result.

.. swr:: Regression suite
   :id: SWR-090
   :status: approved
   :satisfies: STK-017

   The cliforge repository shall contain a regression suite that holds schemas,
   for each schema command lines with the results of an earlier release, and the
   generated files of that release, and the suite shall be run on every change
   to cliforge and on every release.

.. swr:: Differences are listed in the changelog
   :id: SWR-091
   :status: approved
   :satisfies: STK-017

   Every difference between the results stored in the regression suite and the
   results of a release shall be listed in the changelog of that release with
   its reason. A difference in behaviour, as defined in SWR-089, shall refer to
   a bug in the known-issues list, and a release with a difference in behaviour
   that has no such reference shall not be published.

.. swr:: Deprecation warning
   :id: SWR-092
   :status: approved
   :satisfies: STK-022

   When a schema uses a feature that is deprecated, cliforge shall report a
   warning on the standard error stream that gives the file, the line, the
   feature and what replaces it, and shall still generate its output and return
   success.

.. swr:: Lifetime of a deprecated feature
   :id: SWR-093
   :status: approved
   :satisfies: STK-022

   A feature shall be removed only in a major release, and only if the previous
   major version contained at least one minor release in which cliforge reported
   it as deprecated.

.. swr:: List of deprecated features
   :id: SWR-094
   :status: approved
   :satisfies: STK-022

   Each cliforge release shall list in its documentation every feature that is
   deprecated, with the release that deprecated it and the major release in
   which it will be removed, and its changelog shall list the features that the
   release deprecates or removes.

.. swr:: Requirements agent
   :id: SWR-095
   :status: approved
   :satisfies: STK-023

   Given an issue, the requirements agent shall write draft software
   requirements to a draft file, each with the status draft and a link to a
   stakeholder need, and shall check each draft for the rules of a testable
   requirement: one property, no solution detail, and a link that resolves. It
   shall never set a status of approved.

.. swr:: Test agent
   :id: SWR-096
   :status: approved
   :satisfies: STK-023

   Given one software requirement or design item, the test agent shall write
   draft cmocka tests to a draft file, covering normal, boundary and error
   cases, each test named with its own test identifier and linked to the item it
   verifies. It shall draft the tests from that item alone, without reading the
   implementation.

.. swr:: Trace agent
   :id: SWR-097
   :status: approved
   :satisfies: STK-023

   In CI, the trace agent shall read the trace matrix built from the docs and
   the test results of the run, and shall write a report that lists the
   requirements without a test, the tests without a requirement, the links that
   do not resolve and the tests that failed, each list being equal to the result
   of the deterministic trace checks. The agent shall only read the repository
   and write the report, and shall not change any requirement, design item or
   test.

.. swr:: Agent outputs are drafts that a person approves
   :id: SWR-098
   :status: approved
   :satisfies: STK-023

   Every output of the requirements agent, the test agent and the trace agent
   shall be written as a draft file or a pull request, and shall not enter a
   protected branch without the approval of a person. Each output shall record
   the agent, the model, the version of the skill and the files that the agent
   read.

.. swr:: No recursion in the generated code
   :id: SWR-099
   :status: approved
   :satisfies: STK-026

   The generated ``cmdline.c`` shall contain no function that calls itself,
   directly or through other functions.

.. swr:: Worst-case stack use in the evidence report
   :id: SWR-100
   :status: approved
   :satisfies: STK-026

   The evidence report shall give the worst-case stack use of the parse
   function of the generated parser, in bytes, as determined by the compiler for
   the build the report describes, and shall state that the stack use of library
   functions and of the caller's callbacks is not included.

.. swr:: No conditional compilation on the environment
   :id: SWR-101
   :status: approved
   :satisfies: STK-002

   The generated ``cmdline.c`` and ``cmdline.h`` shall contain no preprocessor
   condition that depends on the C standard, the compiler, the C library or the
   host, so that the same code is compiled for C89, C99 and C11. Include guards
   and the guard for C++ linkage are the only conditions allowed.

.. swr:: The cliforge command line
   :id: SWR-102
   :status: approved
   :satisfies: STK-001

   cliforge shall be run as ``cliforge --output <directory> <schema file>``,
   with the option forms of SWR-027 and SWR-031 and the short name ``-o`` for
   the output directory. The option ``--posix-layer`` asks for the convenience
   layer and its tests (SWR-112). ``--version`` shall print the cliforge version on the
   standard output, and ``--help`` shall print a usage text. A command line that
   does not follow this form shall be rejected with a usage text on the standard
   error stream.

.. swr:: Exit status of cliforge
   :id: SWR-103
   :status: approved
   :satisfies: STK-007

   cliforge shall return 0 when it has generated its output, 1 when it found an
   error in the schema, 2 when its command line was wrong, 3 when it could not
   read the top-level schema file or write to the output directory, and 4 when it
   detected an error of its own. It shall leave no file in the output directory for any
   code other than 0, and the meaning of the codes shall not change within a
   major version.

.. swr:: State of the caller's structure after a rejection
   :id: SWR-104
   :status: approved
   :satisfies: STK-005

   When the generated parse function returns a non-zero code, it shall leave the
   caller's structure in this state: the record of whether it appeared is false
   for every option and positional parameter, the count of every repeatable
   option is zero, and every other value field holds the option's default value,
   or zero, or a null pointer for a string, if the option has no default. This
   holds for every fault class, including an invalid call whose structure
   pointer is not null.

.. swr:: Result independent of the earlier contents of the structure
   :id: SWR-105
   :status: approved
   :satisfies: STK-019

   For a given command line, the generated parse function shall leave the same
   values in the caller's structure whatever the structure held before the
   call, including the result of an earlier call, so that the caller need not
   initialise it. This holds for every field that SWR-034, SWR-035, SWR-036,
   SWR-085 and SWR-104 describe, and for every element of a repeatable option's
   array below its count.

.. swr:: Invalid call of the parse function
   :id: SWR-106
   :status: approved
   :satisfies: STK-005

   When the generated parse function is called with a null pointer for the
   caller's structure, a negative argument count, a null argument vector and an
   argument count above zero, or a null element among the first argc elements
   of the vector, it shall reject the call without undefined behaviour. It shall
   return a non-zero code that is defined as a named constant in ``cmdline.h``
   and differs from the code of every other fault class, and shall pass an
   error message with a reason text but no offending element to the callback, as
   SWR-014 describes. If the structure pointer is not null, the parser shall
   leave the structure in the state that SWR-104 describes. An argument count of
   zero is not an invalid call; the parser shall treat it as a command line
   without arguments.

.. swr:: Prefix on every identifier of the generated code
   :id: SWR-107
   :status: approved
   :satisfies: STK-027

   Every identifier that the generated ``cmdline.c`` and ``cmdline.h`` declare or
   define at file scope shall begin with the prefix that the schema gives, or
   with ``cl`` if the schema gives none. This covers functions, including those
   with internal linkage, objects, structure, union and enumeration tags,
   enumeration constants and macros. Functions, objects and tags use the prefix
   in lower case. Enumeration constants and macros use it in upper case, and the
   include guard of ``cmdline.h`` is made from it. Two parsers generated with
   different prefixes shall compile and link into one program without a
   diagnostic and without a duplicate symbol, and each shall work independently
   of the other.

.. swr:: Schema errors for the prefix
   :id: SWR-108
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema whose prefix:

   * is empty, does not start with a lower-case letter, or contains a character
     other than a lower-case letter, a digit or an underscore;
   * is longer than 16 characters;
   * would make the generated identifiers begin with a name that the C library
     reserves, namely ``is``, ``to``, ``str``, ``mem`` or ``wcs`` followed by a
     lower-case letter, or ``cnd_``, ``mtx_``, ``thrd_``, ``tss_`` or
     ``atomic_``;
   * is declared in an imported file instead of the top-level schema file.

   The error report shall name the prefix and the rule it breaks.

.. swr:: Names of the stored fields
   :id: SWR-109
   :status: approved
   :satisfies: STK-001

   In the caller's structure, the generated parser shall name the field of an
   option or of a positional parameter after its long name, or its name, with
   each hyphen replaced by an underscore, and the member structure of an import
   namespace after the namespace. For every field name ``f``, the field that
   records whether the option appeared (SWR-036) shall be named ``f_present``,
   and the field that holds the number of values of a repeatable option shall be
   named ``f_count``. The field that records a request for help (SWR-085) shall
   be named ``help_requested``.

.. swr:: Schema errors for field names
   :id: SWR-110
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema in which, among the options and positional
   parameters of one file, and among the namespaces of the top-level file:

   * a field name, as SWR-109 forms it, or a namespace name, is a keyword of C
     or of C++, including the alternative tokens of C++;
   * two options or positional parameters have the same field name, for example
     ``--max-count`` and ``--max_count``;
   * a field name is the same as a field that the parser adds, namely
     ``f_present`` or ``f_count`` for another field ``f``, or ``help_requested``;
   * a namespace name is the same as the field name of an option or positional
     parameter of the top-level file;
   * two options with the type choice, in one file or in different namespaces,
     whose enumeration tags or enumeration constants (SWR-107) would be equal.

   The error report shall name the item and the rule it breaks. cliforge shall
   not rename any item.

.. swr:: Help text delivered in chunks
   :id: SWR-111
   :status: approved
   :satisfies: STK-025

   The generated parser shall pass the help text to the help callback in one
   call, as an array of chunks together with the number of chunks, so that the
   help text is the chunks joined in order. Every chunk shall be a
   null-terminated string of at most 500 bytes, so that no string literal in the
   generated sources is longer than the 509 characters that C89 guarantees.
   Cutting the text into chunks shall not change, add or remove any character of
   the help text that SWR-086 describes.

.. swr:: The layer is generated on request only
   :id: SWR-112
   :status: approved
   :satisfies: STK-029

   cliforge shall write the files of the convenience layer, and the tests of the
   layer, only when its command line contains the option ``--posix-layer``.
   Otherwise it shall write no file of the layer. The files ``cmdline.c`` and
   ``cmdline.h`` shall be byte-identical whether or not the option is given.

.. swr:: Files and names of the layer
   :id: SWR-113
   :status: approved
   :satisfies: STK-029

   With the option ``--posix-layer``, cliforge shall write the layer source
   ``cmdline_posix.c`` and the layer header ``cmdline_posix.h`` into the output
   directory. Every identifier that they declare or define at file scope shall
   begin with the prefix of SWR-107 followed by ``_posix``, with the case rules
   of SWR-107. The layer shall use only what ``cmdline.h`` declares and shall not
   depend on anything else in ``cmdline.c``.

.. swr:: One call for the program
   :id: SWR-114
   :status: approved
   :satisfies: STK-029

   The layer shall declare one function that takes the argument count, the
   argument vector and the caller's result structure, calls the parse function of
   the parser with callbacks that the layer supplies, and returns an exit
   status. The caller shall need no other code to obtain the result and the
   exit status.

.. swr:: Errors on the standard error stream
   :id: SWR-115
   :status: approved
   :satisfies: STK-029

   When the parser rejects the command line or the call, the layer shall write
   one line to the standard error stream that gives the reason text and, where
   they are present, the offending element, the option and the other option of
   the error that the parser reports, and that ends with a line feed. It shall
   write nothing to the standard output stream.

.. swr:: Help on the standard output stream
   :id: SWR-116
   :status: approved
   :satisfies: STK-029

   When help was requested, the layer shall write the help text, the chunks in
   order and nothing else, to the standard output stream, and nothing to the
   standard error stream.

.. swr:: Exit status and end of the program
   :id: SWR-117
   :status: approved
   :satisfies: STK-029

   The function of the layer shall return zero when the parser returns zero and
   a documented non-zero status when the parser returns a non-zero code. When
   the setting ``on-error`` is ``exit``, the layer shall, after it has written
   the message of SWR-115, call ``exit`` with that status. When the setting
   ``on-help`` is ``exit`` and help was requested, the layer shall, after it has
   written the help text, call ``exit`` with status zero. When a setting is
   ``return``, the layer shall return the status and not end the program. The
   callbacks that the layer supplies to the parser shall not end the program
   themselves.

.. swr:: Warning-free compilation of the layer
   :id: SWR-118
   :status: approved
   :satisfies: STK-029

   The layer sources, built together with ``cmdline.c``, shall compile with GCC
   without any diagnostic, once for each of ``-std=c89``, ``-std=c99`` and
   ``-std=c11``, with ``-Wall -Wextra -Wpedantic -Werror``, and shall call only
   functions of the C standard library.

.. swr:: Generation of the layer tests
   :id: SWR-119
   :status: approved
   :satisfies: STK-030

   With the option ``--posix-layer``, cliforge shall also write the unit tests
   and the system tests of the layer into the output directory, so that they
   can be built together with the layer and the parser. They shall be written in
   C99 using only cmocka 2.x and the standard C library, with no compiler
   extension, except for what a system test needs to start a program.

.. swr:: Unit tests of the layer
   :id: SWR-120
   :status: approved
   :satisfies: STK-030

   The unit tests of the layer shall run the function of the layer with the
   standard output and error streams replaced by test doubles. They shall
   include at least one test for success, one for a help request, one for an
   invalid call and one for each fault class of the parser, each checking what
   was written to each stream and the status returned.
   The unit tests shall also run the function once for each value of each
   setting, with ``exit`` replaced by a test double that records the status it
   receives, and check whether the function called it.

.. swr:: System tests of the layer
   :id: SWR-121
   :status: approved
   :satisfies: STK-030

   The system tests of the layer shall build a program from the layer, the parser
   and a small generated main function, and shall run it as a separate process
   with a list of command lines that includes a valid one, one for each fault
   class and a help request. They shall compare what the process wrote to the
   standard output and to the standard error stream, and its exit status, with
   the expected values.
   The small main function shall write a marker to the standard output after the
   function of the layer returns, so that the tests can tell whether the layer
   returned or ended the program, for each value of each setting.

.. swr:: Coverage reached by the tests of the layer
   :id: SWR-122
   :status: approved
   :satisfies: STK-030

   For each golden schema, the tests of the layer shall reach 100 percent
   statement coverage, 100 percent branch coverage and 100 percent MC/DC
   coverage of ``cmdline_posix.c``, measured with GCC 14 or newer on the C11
   build, except for code that is listed as unreachable together with the
   reason.

.. swr:: Identifiers of the tests of the layer
   :id: SWR-123
   :status: approved
   :satisfies: STK-030

   Every generated test of the layer shall have a name that contains its
   identifier ``GT-layer-<requirement>-<nn>``, which gives the requirement among
   SWR-114 to SWR-117 that it checks and the case number. The trace table of
   SWR-050 shall also give, for each such identifier, the requirement it checks.

.. swr:: Tests of the layer detect faults
   :id: SWR-124
   :status: approved
   :satisfies: STK-030

   When any single fault from the fault catalogue of the layer is introduced into
   the layer that cliforge generates for a golden schema, at least one test of
   the layer shall fail. A fault that does not change the behaviour of the layer
   is excluded and is listed with its reason.

.. swr:: The layer report
   :id: SWR-125
   :status: approved
   :satisfies: STK-031

   One run of the kit command on a generated layer shall build the layer, the
   parser and the tests of the layer, run the unit tests and the system tests,
   measure the coverage and write a layer report as a Markdown file and as a
   JSON file with the same content. The report shall list every test of the layer
   by its identifier with its result, as SWR-055 requires, give the coverage and
   what is not covered, as SWR-056 requires, give the table from SWR-114 to
   SWR-117 to the tests and their results, as SWR-058 requires, and record the
   toolchain, as SWR-066 requires.

.. swr:: The layer report is kept apart
   :id: SWR-126
   :status: approved
   :satisfies: STK-031

   The layer report shall be a file of its own, separate from the evidence report
   of the parser, and shall state that the layer is outside the tool-confidence
   claim of the parser. The result that the kit gives for the parser shall not
   depend on the results of the layer, and the kit shall give a separate result
   for the layer.

.. swr:: MISRA findings of the layer
   :id: SWR-127
   :status: approved
   :satisfies: STK-031

   The layer report shall list every finding of the MISRA check for the layer
   sources with its rule number and location, apart from the findings for the
   parser, and shall state which of them are in the deviation record of the
   layer. It shall name the checker, its version and the rule set it applied.

.. swr:: The layer in the limitations document
   :id: SWR-128
   :status: approved
   :satisfies: STK-014

   The limitations document shall state that the convenience layer is not part
   of the tool-confidence claim for the parser, that it uses the standard
   input and output library, and that a user who uses it in safety-related code
   has to classify and verify it separately.

.. swr:: Settings of the layer
   :id: SWR-129
   :status: approved
   :satisfies: STK-029

   A schema may declare, once for the whole command line, the settings
   ``on-error`` and ``on-help``, each with the value ``exit`` or ``return``. A
   setting that the schema does not declare has the value ``exit``. The settings
   shall affect only the files of the layer: ``cmdline.c`` and ``cmdline.h``
   shall be the same whatever the settings are.

.. swr:: Schema errors for the settings of the layer
   :id: SWR-130
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema in which ``on-error`` or ``on-help`` has a value
   other than ``exit`` or ``return``, or is declared in an imported file instead
   of the top-level schema file. The error report shall name the setting and the
   rule it breaks.

.. swr:: Enabling the configuration file
   :id: SWR-131
   :status: approved
   :satisfies: STK-028

   A schema may enable the configuration file with a setting in the top-level
   schema file. When it is enabled, cliforge shall add the optional options
   ``--config-file`` and ``-C``, each taking a string value, which the parser
   stores and which the help text and the Markdown reference list like the
   declared options; when they do not appear, the parser shall store a null
   pointer for them. cliforge shall reject a schema that declares an option with
   the long name ``config-file`` or the short name ``C``, or that enables the
   setting in an imported file. cliforge shall also reject a schema that enables
   the setting when cliforge is run without ``--posix-layer``, with a message
   that names the setting and the missing option, and the exit status 2.

.. swr:: Format of the configuration file
   :id: SWR-132
   :status: approved
   :satisfies: STK-028

   The layer shall read a configuration file as lines, ended by a line feed or by
   a carriage return and a line feed. A blank line, and a line whose first
   non-blank character is ``#``, shall be ignored. Any other line shall be
   ``name = value``, or for a flag only the name. The name is the long name of an
   option as on the command line without the leading ``--``, with the namespace
   and a period for an imported option, and letter case matters. Spaces around
   ``=`` and at the end of the line are not part of the name or the value, and the
   value is the rest of the line as it is, with no quoting, no escape and no
   comment. The layer shall reject the file, with the file name and the line
   number, for a NUL byte, an unknown name, a line that names a positional
   parameter, a short name, ``help``, ``config-file`` or ``C``, or a flag with a
   value.

.. swr:: Use of the configuration file by the layer
   :id: SWR-133
   :status: approved
   :satisfies: STK-028

   When ``--config-file`` or ``-C`` appears with a file name, the function of the
   layer shall read that file and call the parse function once, with the elements
   of the settings of the file in front of the elements of the command line, in
   the order of the file, as the elements ``--name`` and its value that the user
   could have typed. The file and the command line shall form one command line:
   an option that appears in both, and is not repeatable, shall be rejected as
   SWR-022 requires, and the values of a repeatable option from both together
   shall stay within its maximum count. A file shall not name another file. When
   the parser rejects an element that came from the file, the message of
   SWR-115 shall give the file name and the line number in place of the element.
   When the file cannot be read, the layer shall write a message that gives the
   file name to the standard error stream and treat it as a rejection for the
   status and for the setting ``on-error``.

.. swr:: Template of the configuration file
   :id: SWR-134
   :status: approved
   :satisfies: STK-028

   With ``--posix-layer`` and the configuration file enabled, cliforge shall
   write a template file into the output directory. It shall have a header
   comment with the cliforge version and no date, path or host name, and then, in
   the order of the schema and for every option, including those of imported
   files, the help text as comment lines, a comment line with the type and the
   range or the choices, and the word required where it is. It shall show every
   default as a comment in the form of the Markdown reference: ``# name = default``
   for an option with a default, ``# name`` for a flag, ``# name =`` with no value
   for a required option and for a repeatable option without a default list, and
   one such line per value for a repeatable option with a default list.

.. swr:: Name of the template
   :id: SWR-135
   :status: approved
   :satisfies: STK-007

   A schema may give the name of the template with a setting of the top-level
   schema file. Without it, the name shall be the prefix followed by ``.conf``.
   cliforge shall reject a name that contains a path separator, is longer than a
   documented limit, is empty, or is equal to the name of another file that
   cliforge generates, and a schema that gives the name in an imported file or
   without enabling the configuration file. The error report shall name the
   setting and the rule it breaks.

.. swr:: Tests of the configuration file
   :id: SWR-136
   :status: approved
   :satisfies: STK-030

   The generated unit tests and system tests of the layer shall cover every rule
   of SWR-132 with a file that follows it and, where it can be broken, a file
   that breaks it, an option given both in the file and on the command line, a
   repeatable option over its maximum count, an unreadable file, and a file that
   names another file. They shall check the file name and the line number in the
   message, and that the template, loaded unchanged with the required options
   given on the command line, gives the defaults of the schema.

.. swr:: Resolution of import paths
   :id: SWR-137
   :status: approved
   :satisfies: STK-015

   cliforge shall resolve the path of an import relative to the directory of the
   file that contains the import, by joining the two as text with ``/`` as the
   separator, and shall neither canonicalise the result nor search any other
   directory. A path component ``..`` is allowed. cliforge shall reject an
   import whose path is empty, is absolute, is longer than a documented limit or
   names a directory. The error report shall give the file and the line of the
   import and the rule it breaks.

.. swr:: Schema errors for types
   :id: SWR-138
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema in which, for an option or a positional
   parameter:

   * the type is missing, or is not a type that the schema grammar names;
   * a key is given that the type does not use, for example a minimum value for
     a string or choices for an integer;
   * the type is a choice and the list of choices is missing or empty;
   * the type is a choice and two choices differ only in letter case, or only in
     the use of a hyphen in place of an underscore;
   * the type is a flag and the item is a positional parameter.

   The error report shall name the item and the rule it breaks.

.. swr:: Required and optional positional parameters
   :id: SWR-139
   :status: approved
   :satisfies: STK-006

   For a positional parameter that the schema declares as required, the
   generated parser shall reject a command line that gives it no value, and, for
   a repeatable positional parameter with a minimum count, a command line that
   gives it fewer values than that count. For a positional parameter that is not
   required and gets no value, the parser shall accept the command line, store
   the default value of the parameter (SWR-035) and record that the parameter
   did not appear (SWR-036). For the order of SWR-026, a missing required
   positional parameter is reported after the missing required options, and the
   positional parameters in the order of their declaration.

.. swr:: Schema error for the order of positional parameters
   :id: SWR-140
   :status: approved
   :satisfies: STK-007

   cliforge shall reject a schema in which a required positional parameter
   follows a positional parameter that is not required, because the positional
   arguments are assigned in the order of declaration. The error report shall
   name both positional parameters and the rule it breaks.
