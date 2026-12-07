Convenience layer
=================

The optional layer for POSIX programs (D-23, STK-029) and its tests. It sits on
top of the parser interface (ARC-001 to ARC-003) and is outside the
tool-confidence claim for the parser.

.. arc:: Convenience layer
   :id: ARC-004
   :status: approved
   :implements: SWR-112; SWR-113; SWR-114; SWR-115; SWR-116; SWR-117; SWR-118; SWR-129; SWR-131; SWR-132; SWR-133

   When cliforge is run with ``--posix-layer``, it writes ``cmdline_posix.c`` and
   ``cmdline_posix.h`` next to the parser. The layer uses only what
   ``cmdline.h`` declares (ARC-001, ARC-002) and the C standard library, so the
   parser files are the same with or without it.

   The layer declares one function. It takes ``argc``, ``argv`` and the result
   structure, supplies an error callback and a help callback to the parser,
   calls the parse function, and returns the exit status for the program. The
   error callback writes one line to the standard error stream from the error
   structure. The help callback writes the chunks, in order, to the standard
   output stream. When the setting ``on-error`` or ``on-help`` is ``exit`` (the
   default), the layer's function calls ``exit`` after the message or the help
   text has been written and the parser has returned. With ``return`` it returns
   the status. The callbacks do not end the program.

   Every file-scope identifier of the layer begins with the schema prefix
   followed by ``_posix``, so two parsers with their layers can be linked into
   one program (ARC-003).

   When the schema enables the configuration file, cliforge adds the options
   ``--config-file`` and ``-C`` to the parser as an ordinary optional string
   option. The layer reads the file named by it, turns each line into the
   elements that the user could have typed, puts them in front of the elements
   of the command line, and calls the parse function once. There is no
   precedence between the file and the command line: an option in both is the
   normal count error. The layer's error callback gives the file name and the
   line number for an element that came from the file. The parser has no part in
   reading the file.

   The layer may use the standard input and output library, which the parser
   may not. The decisions for it are in D-23.

.. arc:: Tests and report of the layer
   :id: ARC-005
   :status: approved
   :implements: SWR-119; SWR-120; SWR-121; SWR-122; SWR-123; SWR-124; SWR-125; SWR-126; SWR-127; SWR-136

   With ``--posix-layer``, cliforge also writes the tests of the layer: unit
   tests that run the layer's function with test doubles for the output
   streams, and system tests that build a program from the layer, the parser
   and a small main function and run it as a process. Both kinds are cmocka
   tests in C99 and carry identifiers ``GT-layer-<requirement>-<nn>``, which are
   added to the trace table of the parser's tests.

   The kit builds and runs these tests in a step of its own, after the steps for
   the parser, and writes a layer report in Markdown and JSON in a file of its
   own. The report has the test results, the coverage of ``cmdline_posix.c``,
   the trace table, the MISRA findings for the layer and the toolchain. The
   result of the parser's evidence report does not depend on it, and the layer
   report says that the layer is outside the claim for the parser.

   The tests of the layer also cover the configuration file: its format, its
   use together with the command line, its error messages and the template,
   which loaded unchanged must give the defaults.

   How the unit tests replace the output streams, and how a system test
   starts the program, is detailed design.
