Generated parser interface
==========================

The contract between the generated parser and the program that uses it. The
reasons for each choice are in the decision records (``decisions``).

.. arc:: Parse function and callbacks
   :id: ARC-001
   :status: approved
   :implements: SWR-013; SWR-014; SWR-015; SWR-085; SWR-106; SWR-111; SWR-139

   ``cmdline.h`` declares one parse function. It takes ``int argc``,
   ``char *const *argv``, a pointer to the result structure (ARC-002) and a
   pointer to a callbacks structure, which may be null. It returns an
   enumeration whose value zero means success and whose other values are the
   fault classes, among them the invalid call of SWR-106.

   The callbacks structure holds, in this order, an error callback, a help
   callback and a ``void *`` for the caller's own data. A null structure or a
   null callback means that there is none. Both callbacks return nothing and
   take the caller's pointer first.

   The error callback receives a pointer to a structure with the return code, a
   reason text, the command line element that caused the fault, the option the
   value belongs to and the other option of a conflict or dependency. Fields
   that do not apply are null. The element points into ``argv``; the option
   names are constants of the generated code.

   The help callback receives a pointer to a structure with an array of chunks
   of at most 500 bytes and their number. The help text is the chunks joined in
   order.

   The parser calls at most one callback, once, as its last step, when the
   result structure holds its final state. A callback does not call a generated
   parser, change the result structure or ``argv``, or leave by ``longjmp`` or
   ``exit``. Later releases within a major version only append fields to the end
   of these structures. The structures and the enumeration are written with
   ``struct`` and ``enum``, without typedefs.

   Decisions: AD-01, AD-02, AD-06, AD-07.

.. arc:: Result structure
   :id: ARC-002
   :status: approved
   :implements: SWR-034; SWR-035; SWR-036; SWR-081; SWR-104; SWR-105; SWR-109

   ``cmdline.h`` declares one result structure. The caller provides it and the
   parse function fills it. It has a fixed size known at compile time and holds
   no pointer to memory of the parser, so the caller can place it on the stack
   or in static storage.

   For every option and positional parameter it holds a value field, named after
   the option, and a presence field ``f_present``. A repeatable option has an
   array whose capacity is its maximum count from the schema, and a count field
   ``f_count``. The options of each import namespace are one member structure,
   named after the namespace and laid out in the same way. A field
   ``help_requested`` records a request for help.

   Integers have the fixed-width types of ``<stdint.h>``. Booleans, flags and
   every presence and help field are ``uint8_t`` holding 0 or 1. A choice is an
   enumeration. A string is a ``const char *`` that points into ``argv``. Counts
   are ``size_t``.

   The parser resets the whole structure at the start of every call, so the
   caller need not initialise it. On success it holds the parsed values and the
   defaults of the options that did not appear. When the parse function returns
   a non-zero code, it holds the state of SWR-104: nothing present, every count
   zero, every value at its default or zero.

   Decisions: AD-02, AD-03, AD-04, AD-05.

.. arc:: Generated files and names
   :id: ARC-003
   :status: approved
   :implements: SWR-037; SWR-048; SWR-082; SWR-107; SWR-112; SWR-113; SWR-134

   For one schema, cliforge writes these files into the output directory: the
   parser source ``cmdline.c``, the header ``cmdline.h``, the reference
   ``cmdline.md``, and the test sources with their trace table. The names of the
   first three are fixed. The names of the test files and of the trace table are
   set in the detailed design.

   ``cmdline.c`` includes ``cmdline.h`` and the C library headers
   ``<stddef.h>`` and ``<stdint.h>``, and no header for input and output or for
   memory allocation. ``cmdline.h`` is self-contained.

   Every identifier at file scope in ``cmdline.c`` and ``cmdline.h`` begins with
   the prefix of the schema, or with ``cl`` if the schema gives none. Functions,
   objects and tags use the prefix in lower case; enumeration constants and
   macros in upper case; the include guard is made from it. Field names inside
   the structures follow the options and are not prefixed (ARC-002).

   Two parsers in one program need different prefixes and separate output
   directories, because the file names are fixed. The program's include paths
   select the header. A program that links two parsers with the same prefix
   gets duplicate symbols; the interface documentation says so.

   With ``--posix-layer`` it also writes ``cmdline_posix.c`` and
   ``cmdline_posix.h`` (ARC-004), and the tests of the layer (ARC-005). Without
   the option it writes none of them, and the files above are the same either
   way.

   When the schema enables the configuration file, it also writes the template
   of that file (ARC-004). The name of the template is the prefix followed by
   ``.conf``, or the name that the schema gives.

   Decisions: AD-04, AD-05.
