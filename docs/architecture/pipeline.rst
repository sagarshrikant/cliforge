Pipeline of cliforge
====================

How the generator itself is built: the stages, where files are touched, and
what each part receives and produces.

.. arc:: Pipeline of cliforge
   :id: ARC-006
   :status: approved
   :implements: SWR-037; SWR-038; SWR-039; SWR-040; SWR-041; SWR-042; SWR-043; SWR-044; SWR-045; SWR-046; SWR-047; SWR-103; SWR-108; SWR-110; SWR-130; SWR-131; SWR-135; SWR-137; SWR-138; SWR-140

   cliforge is a sequence of parts, each a function of what it receives.

   The loader reads the top-level schema file and, following its imports, the
   imported files, and passes the text of each with its file name to the parser.
   The parser turns the text of one file into a syntax tree and reports syntax
   errors. If any file has a syntax error, cliforge reports all of them, sorted
   by file and line, and stops with status 1.

   The validator takes the syntax trees, applies the schema rules and the import
   rules, and reports every violation up to the documented limit. Only when it
   finds none does it produce the checked model, which holds the C names of
   everything (SWR-107, SWR-109) and identifies a file by its namespace, not by
   its path. If it finds any, cliforge stops with status 1.

   The generators take the checked model and produce text in memory: the parser
   source and header, the Markdown reference, the tests of the parser, and, with
   ``--posix-layer``, the layer and its tests. The test generator reads only the
   checked model and has its own evaluator for the expected results; it shares
   no behaviour code with the C generator.

   The writer receives the finished texts. It writes them first to a temporary
   place inside the output directory and moves them into place only when every
   write has succeeded, and it removes the temporary files when one fails. No
   file is left in the output directory for any status other than 0.

   Only the loader and the writer touch files. The statuses 2 (wrong command
   line), 3 (a file cannot be read or written) and 4 (an error of cliforge's own)
   are produced by ``main``, the loader and the writer. The whole run uses one
   context structure that holds the arena, the error list and the limits, and no
   other mutable state. The coding rules of AD-11 hold for every part.

   Decisions: AD-08, AD-09, AD-10, AD-11.
