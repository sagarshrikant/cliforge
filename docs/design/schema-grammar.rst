Schema grammar
==============

A schema file describes one command line. This document is the whole definition
of the syntax (AD-15): what the reader of cliforge accepts as characters and
tokens, how a file is built, and the keys of each part. It is written one
section at a time and is a draft until every section has been reviewed.

An example of a schema, to show the shape. The rules follow in the sections.

.. code-block:: text

   schema cliforge v1

   settings {
     prefix   = "cc"
     on-error = return
   }

   import "net.cf" as net

   option port {
     type    = uint16
     short   = "p"
     min     = 1
     default = 8080
     help    = "Port to listen on."
   }

   option level {
     type    = choice
     choices = [quiet, normal, verbose]
     default = normal
     help    = "How much to print."
   }

The keys shown here are examples. Sections 3 to 6 define them.

1. Lexical rules
----------------

.. dd:: Characters and lines of a schema file
   :id: DD-001
   :status: approved
   :implements: SWR-038; SWR-043; SWR-044

   The reader takes the whole file as a sequence of bytes and checks, in this
   order, before it looks at any token:

   * The file is at most the documented size limit (DD-003).
   * The bytes are valid UTF-8, as RFC 3629 defines it: no overlong forms, no
     surrogates, nothing above U+10FFFF.
   * The file does not begin with a byte order mark (U+FEFF).
   * The file contains no control character, meaning a code point below U+0020
     or the code point U+007F, other than the tab (U+0009), the line feed
     (U+000A) and the carriage return (U+000D), which may be used only as part
     of a line end.

   A line ends with a line feed or with a carriage return followed by a line
   feed. A carriage return that is not followed by a line feed is an error. A
   line is at most the documented length (DD-003), counted in bytes without the
   line end. Lines are numbered from 1 in the order of the file, and a line
   number in an error report is the number of the line where the offending
   token starts. The last line need not end with a line end. An empty file is
   not a syntax error here; the rules of the structure (section 2) decide
   whether it is a schema.

   An error in this group is reported at the first offending byte, and the
   reader reports no further error for the same file in this group.

.. dd:: Tokens of a schema file
   :id: DD-002
   :status: approved
   :implements: SWR-038; SWR-043

   Between tokens, spaces (U+0020) and tabs may stand. The tokens are:

   * **Comment.** ``#`` and everything up to the line end. A comment is
     discarded. It may follow a statement or stand on a line of its own.
   * **Name.** A letter, followed by any number of letters, digits, hyphens and
     underscores. A letter is ``A-Z`` or ``a-z``. A name is at most the
     documented length (DD-003). Upper and lower case are different. A name
     that starts with a digit, a hyphen or an underscore is not a name.
   * **Qualified name.** A name, a period and a name, with nothing between them,
     for example ``net.port``. It is used only to refer to an option of an
     imported file (section 5). Each of the two names follows the rules of a
     name.
   * **String.** ``"``, characters, ``"``, on one line. A character is any code
     point that is not a control character (DD-001), ``"`` or ``\``. The escape
     sequences are ``\"``, ``\\``, ``\n`` and ``\t``. Any other escape sequence
     is an error. A string cannot contain a null character. A string is at most
     the documented length (DD-003), counted in bytes after the escapes are
     resolved.
   * **Integer.** An optional ``+`` or ``-`` followed by decimal digits, with no
     leading zero unless the number is ``0``; or ``0x`` followed by one or more
     hexadecimal digits, upper or lower case, with no sign. The value shall be
     in the range from -9223372036854775808 to 18446744073709551615, so that
     the bounds of every integer type of the schema can be written. A token that
     starts with a digit, or with a sign followed by a digit, and is not an
     integer in this sense, for example ``1.5``, ``1_000``, ``0b1`` or ``007``,
     is an error; the reader takes all following letters, digits, ``_`` and
     ``.`` as part of that token.
   * **Punctuation.** ``{``, ``}``, ``[``, ``]``, ``=`` and ``,``.
   * **Line end.** As in DD-001. It ends a statement, except inside brackets
     (DD-004).

   Whether a name is a keyword or a plain name depends on the place where it
   stands. The words ``schema``, ``settings``, ``import``, ``as``, ``option``,
   ``positional``, ``true`` and ``false`` have a meaning only at the places that
   section 2 gives them.

.. dd:: Limits of the lexical rules
   :id: DD-003
   :status: approved
   :implements: SWR-044

   cliforge has named limits, each a constant in the source with the value in
   the table below. A file or a token over a limit is a schema syntax error that
   names the limit (SWR-044). The values are proposals. They are fixed when the
   arena is sized in the design of the memory (AD-09), and the table is then
   updated.

   .. list-table::
      :header-rows: 1
      :widths: 28 22 50

      * - Limit
        - Proposed value
        - What it limits
      * - ``MAX_FILE_BYTES``
        - 262144
        - The size of one schema file, in bytes.
      * - ``MAX_LINE_BYTES``
        - 4096
        - One line of a file, without the line end.
      * - ``MAX_STRING_BYTES``
        - 4096
        - One string after the escapes are resolved. Help texts are limited by
          this.
      * - ``MAX_NAME_BYTES``
        - 64
        - One name.

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

Each error has a class name, which is the stable part of the report, and a
reason text. Section 7 collects the classes of all sections. The position is the
file and the line of the first offending byte or token.

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Class
     - Cause
   * - ``file-too-large``
     - The file is over ``MAX_FILE_BYTES``.
   * - ``invalid-utf8``
     - A byte sequence that is not valid UTF-8.
   * - ``byte-order-mark``
     - The file begins with a byte order mark.
   * - ``control-character``
     - A control character other than tab, or a carriage return without a line
       feed.
   * - ``line-too-long``
     - A line over ``MAX_LINE_BYTES``.
   * - ``name-too-long``
     - A name over ``MAX_NAME_BYTES``.
   * - ``unterminated-string``
     - A string without its closing ``"`` on the same line.
   * - ``bad-escape``
     - An escape sequence other than the four of DD-002.
   * - ``string-too-long``
     - A string over ``MAX_STRING_BYTES``.
   * - ``bad-integer``
     - A token that starts like an integer and is not one of DD-002, or an
       integer outside its range.
   * - ``unexpected-character``
     - Any other character where a token should start.

2. Structure of a schema file
-----------------------------

Section 2 gives the form of the lines, the lists, the blocks and the first line
of a file. The keys inside each block are given in sections 3 to 6.

The reader checks the names of blocks and keys, the kind of each value and the
repeated keys, because an unknown name is a syntax error (SWR-038). The rules
that relate values to each other, such as a minimum above a maximum, are checked
by the validator (AD-08).

.. dd:: Form of a schema file
   :id: DD-004
   :status: approved
   :implements: SWR-038; SWR-043

   A file has this form. In the notation, ``{ x }`` is zero or more of ``x``,
   ``[ x ]`` is zero or one, ``|`` is a choice, a word in quotes is that word
   and the other names are tokens or parts as DD-002 and this item define.

   .. code-block:: text

      file         = version-line { item } ;
      version-line = "schema" name name line-end ;
      item         = settings | import | option | positional ;
      settings     = "settings" "{" line-end { entry } "}" line-end ;
      import       = "import" string "as" name line-end ;
      option       = "option" name "{" line-end { entry } "}" line-end ;
      positional   = "positional" name "{" line-end { entry } "}" line-end ;
      entry        = name "=" value line-end ;
      value        = string | integer | "true" | "false" | name | qualified-name
                   | list ;
      list         = "[" [ value { "," value } [ "," ] ] "]" ;

   An empty line, a line with only a comment and a comment after a statement may
   stand anywhere that a line end may. Each statement is written on one line,
   and the opening brace of a block is on the line of its keyword. The closing
   brace stands alone on its line. Blocks do not nest.

   Inside the brackets of a list the line ends, comments and spaces are ignored,
   so that a long list can be written over several lines. All values in a list
   have the same kind: all strings, all integers, all booleans or all names, where
   a name and a qualified name count as one kind. A list does not contain a
   list. An empty list is allowed.

   After a syntax error the reader skips to the end of the line and goes on with
   the next statement. After an error in the opening line of a block, or in a
   list, it skips to the line that closes the block, so that one broken line does
   not cause an error for every line behind it. A block that is not closed at
   the end of the file is an error at the line of its opening.

.. dd:: Top level of a schema file
   :id: DD-005
   :status: approved
   :implements: SWR-038; SWR-077; SWR-079

   The first statement of a file, comments and empty lines apart, is the version
   line ``schema cliforge v1``. A file that begins with something else, and an
   empty file, has the error ``missing-schema-version``; a file whose version
   line has other words has the error ``unsupported-schema-version``, and the
   report names the version that this cliforge supports.

   After the version line a file contains these items, in any order and in any
   number, except where it says otherwise.

   .. list-table::
      :header-rows: 1
      :widths: 20 14 66

      * - Item
        - How often
        - What it is
      * - ``settings``
        - at most once
        - The settings of the whole command line (section 3).
      * - ``import``
        - any number
        - One import of another schema file under a namespace (section 6).
      * - ``option``
        - any number
        - One option, with its name (section 5).
      * - ``positional``
        - any number
        - One positional parameter, with its name (section 5).

   The declaration order of options is the order of their blocks in the file.
   The same holds for positional parameters and imports. A name may be used
   before the block that declares it. The order of the entries inside a block
   does not matter.

   An imported file has the same form. Which items it may contain is a rule of
   the validator, not of the reader (SWR-039, SWR-130), because the rule is
   about the relation between a file and its importer.

   A word at the start of a statement that is none of the four is the error
   ``unknown-item``. An entry whose key the block does not define is
   ``unknown-key``. A key twice in one block is ``duplicate-key``. A second
   ``settings`` block is ``duplicate-settings``. A block keyword without its
   name, other than ``settings``, is ``missing-name``. A value of another kind
   than the key needs, for example a string where an integer is needed, is
   ``wrong-value-kind``, and a list that mixes kinds is ``mixed-list``.

.. dd:: Limits of the structure
   :id: DD-006
   :status: approved
   :implements: SWR-044

   The limits below are named constants like those of DD-003. The values are
   proposals, to be fixed with the sizing of the arena (AD-09). Going over one is
   a schema syntax error of the class ``limit-exceeded`` that names the limit.

   .. list-table::
      :header-rows: 1
      :widths: 28 22 50

      * - Limit
        - Proposed value
        - What it limits
      * - ``MAX_OPTIONS_PER_FILE``
        - 256
        - ``option`` blocks in one file.
      * - ``MAX_POSITIONALS_PER_FILE``
        - 16
        - ``positional`` blocks in one file.
      * - ``MAX_IMPORTS``
        - 16
        - ``import`` statements in the top-level file.
      * - ``MAX_LIST_ELEMENTS``
        - 256
        - Values in one list.

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Class
     - Cause
   * - ``expected-token``
     - A token that the form of DD-004 does not allow at this place; the report
       says what was expected. Includes a block that is not closed.
   * - ``missing-schema-version``
     - The first statement is not the version line.
   * - ``unsupported-schema-version``
     - The version line names another version.
   * - ``unknown-item``
     - A statement that starts with a word that is not an item.
   * - ``missing-name``
     - An ``option`` or ``positional`` without a name.
   * - ``duplicate-settings``
     - A second ``settings`` block.
   * - ``unknown-key``
     - A key that the block does not define.
   * - ``duplicate-key``
     - A key twice in one block.
   * - ``wrong-value-kind``
     - A value of another kind than the key needs.
   * - ``mixed-list``
     - A list whose values are not all of one kind.
   * - ``limit-exceeded``
     - A count over a limit of DD-006; the report names the limit.

3. The settings block
---------------------

The ``settings`` block holds what applies to the whole command line and not to
one option. It appears at most once, and only in the top-level schema file.
Every key is optional, and an empty block is valid. A schema without a block has
the default of every key.

.. dd:: Keys of the settings block
   :id: DD-007
   :status: approved
   :implements: SWR-107; SWR-108; SWR-129; SWR-131; SWR-135

   The reader accepts these keys and no others in a ``settings`` block, each
   once, with the kind of value in the table. The validator checks the values
   (DD-008).

   .. list-table::
      :header-rows: 1
      :widths: 18 12 30 40

      * - Key
        - Value
        - Allowed values
        - Default and meaning
      * - ``prefix``
        - string
        - One to 16 characters: a lower-case letter first, then lower-case
          letters, digits and underscores. Not one of the names that the C
          library reserves.
        - ``"cl"``. Starts every file-scope identifier of the generated code
          (SWR-107).
      * - ``on-error``
        - name
        - ``exit`` or ``return``
        - ``exit``. What the layer does after it printed an error (SWR-129).
          It changes only the layer files.
      * - ``on-help``
        - name
        - ``exit`` or ``return``
        - ``exit``. What the layer does after it printed the help text
          (SWR-129). It changes only the layer files.
      * - ``config-file``
        - boolean
        - ``true`` or ``false``
        - ``false``. With ``true``, cliforge adds the option ``--config-file``
          with the short name ``-C`` and writes the template (SWR-131,
          SWR-134). It needs ``--posix-layer`` on the cliforge command line.
      * - ``config-template``
        - string
        - A file name: not empty, no ``/``, at most
          ``MAX_TEMPLATE_NAME_BYTES``, not the name of another generated file.
        - The prefix and ``.conf``. The name of the template file (SWR-135).
          Allowed only with ``config-file = true``.

   The option ``--posix-layer`` is a flag of the cliforge command line and not
   a key of the schema (D-23), so that the same schema serves with and without
   the layer. ``config-file`` is the one key that depends on it.

   The options ``--config-file`` and ``-C`` that cliforge adds are not options
   of the schema. A schema cannot declare them (SWR-131). They have no default:
   when they are not on the command line, the parser stores a null pointer for
   them.

.. dd:: Checks of the settings
   :id: DD-008
   :status: approved
   :implements: SWR-108; SWR-130; SWR-131; SWR-135

   The validator (AD-08) checks the settings after the reader has accepted the
   file. The error report names the setting and the rule that it breaks.

   * ``prefix``: empty; not starting with a lower-case letter or containing a
     character other than a lower-case letter, a digit or ``_``; longer than 16
     characters; beginning with a name that the C library reserves, as SWR-108
     lists them. The list of reserved names is part of the design of the
     validator.
   * ``on-error`` and ``on-help``: a name other than ``exit`` or ``return``.
   * ``config-file``: a schema that declares an option with the long name
     ``config-file`` or the short name ``C`` (SWR-131).
   * ``config-template``: given without ``config-file = true``; empty; with a
     ``/``; longer than ``MAX_TEMPLATE_NAME_BYTES``; equal to the name of a file
     that cliforge generates (ARC-003).
   * ``settings`` in an imported file: the whole block is an error there, so
     that the rules of SWR-108, SWR-130, SWR-131 and SWR-135 for an imported
     file are one rule. The report names the first key of the block.

   One check is made after the validator, by ``main``: a schema with
   ``config-file = true`` and a cliforge command line without ``--posix-layer``
   is rejected with exit status 2 and a message that names the setting and the
   missing option (SWR-131). It is a usage error and not a schema error, so it
   has no class below.

   The limit ``MAX_TEMPLATE_NAME_BYTES`` has the proposed value 64, to be fixed
   with the others when the arena is sized.

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

All are errors of the validator and have exit status 1.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Class
     - Cause
   * - ``prefix-empty``
     - The prefix is the empty string.
   * - ``prefix-bad-character``
     - The first character is not a lower-case letter, or a later one is not a
       lower-case letter, a digit or ``_``.
   * - ``prefix-too-long``
     - The prefix has more than 16 characters.
   * - ``prefix-reserved``
     - The prefix would start the generated names with a name that the C library
       reserves.
   * - ``bad-layer-setting``
     - ``on-error`` or ``on-help`` has a value other than ``exit`` or
       ``return``.
   * - ``reserved-option-name``
     - The schema declares ``config-file`` or ``C`` as an option name.
   * - ``template-without-config-file``
     - ``config-template`` is given and ``config-file`` is not ``true``.
   * - ``template-name-empty``
     - The template name is the empty string.
   * - ``template-name-separator``
     - The template name contains ``/``.
   * - ``template-name-too-long``
     - The template name is over ``MAX_TEMPLATE_NAME_BYTES``.
   * - ``template-name-clash``
     - The template name is the name of another generated file.
   * - ``settings-in-import``
     - An imported file contains a ``settings`` block.

4. Types
--------

Every option and every positional parameter has a type, written ``type = <name>``.
This section lists the types, the keys that belong to each type and the rules for
their values. The keys that do not depend on the type (names, help, required,
counts, conflicts and dependencies) are in section 5.

.. dd:: Types of values
   :id: DD-009
   :status: approved
   :implements: SWR-017; SWR-018; SWR-019; SWR-020; SWR-025; SWR-029; SWR-034; SWR-138

   The value of ``type`` is one of the names in the table. Any other name is the
   error ``unknown-type``, found by the validator because the reader does not
   know the list of types.

   .. list-table::
      :header-rows: 1
      :widths: 16 22 62

      * - Type
        - C type (AD-04)
        - What the command line may give
      * - ``int8``, ``int16``, ``int32``, ``int64``
        - ``int8_t`` to ``int64_t``
        - A signed integer in the range of the type (SWR-017).
      * - ``uint8``, ``uint16``, ``uint32``, ``uint64``
        - ``uint8_t`` to ``uint64_t``
        - An unsigned integer in the range of the type (SWR-017).
      * - ``bool``
        - ``uint8_t``, 0 or 1
        - ``true``, ``false``, ``1`` or ``0``, as the value of the option
          (SWR-018).
      * - ``flag``
        - ``uint8_t``, 0 or 1
        - No value. The option is set when it appears (SWR-029).
      * - ``string``, ``file``, ``dir``, ``path``
        - ``const char *``
        - Any text, within the length limits. The four types behave the same:
          cliforge makes no check of the file system. The name is shown in the
          help text and in the Markdown reference, so that the reader knows
          what the program expects.
      * - ``choice``
        - ``enum``, one constant per choice
        - Exactly one of the choices that the schema lists (SWR-020).

   The type ``flag`` is not allowed for a positional parameter, because a
   positional parameter always has a value (``flag-positional``).

.. dd:: Keys that belong to a type
   :id: DD-010
   :status: approved
   :implements: SWR-019; SWR-020; SWR-025; SWR-035; SWR-039; SWR-110; SWR-138

   The reader accepts these keys in an ``option`` or ``positional`` block, with
   the kind of value in the table. Which type may use which key is checked by
   the validator.

   .. list-table::
      :header-rows: 1
      :widths: 18 14 24 44

      * - Key
        - Value
        - Types
        - Meaning
      * - ``type``
        - name
        - all
        - The type (DD-009). Required.
      * - ``min``
        - integer
        - the integer types
        - The smallest value, inclusive. Default: the smallest value of the
          type.
      * - ``max``
        - integer
        - the integer types
        - The largest value, inclusive. Default: the largest value of the type.
      * - ``min-length``
        - integer
        - ``string``, ``file``, ``dir``, ``path``
        - The shortest value in bytes, without the terminating null. Default 0.
      * - ``max-length``
        - integer
        - ``string``, ``file``, ``dir``, ``path``
        - The longest value in bytes. Required (SWR-039).
      * - ``choices``
        - list of names
        - ``choice``
        - The values that are allowed, in the order of the list. Required, at
          least one (``choices-empty``).
      * - ``default``
        - any kind
        - all
        - The value when the option does not appear. Whether it is required is
          a rule of section 5. The reader accepts every kind, because the kind
          depends on the type.

   A key that the type does not use is the error ``key-not-for-type``, for
   example ``min`` for a string. A missing ``type``, a missing ``max-length`` of
   a string and a missing ``choices`` of a choice are ``missing-key``.

   Checks of the validator for the values:

   * ``min`` and ``max`` lie in the range of the type, and ``min`` is not above
     ``max`` (``bound-out-of-range``, ``min-above-max``). The same holds for
     ``min-length`` and ``max-length``, whose lower limit is 0.
   * The ``default`` has the kind of the type: an integer for an integer type, a
     boolean for ``bool`` and ``flag``, a string for a string type, a name that
     is in ``choices`` for ``choice``. Its value follows the rules of its own
     option, so an integer lies between ``min`` and ``max`` and a string
     between ``min-length`` and ``max-length`` (``bad-default``).
   * The default of a ``flag`` is ``false`` (``flag-default-true``).
   * The names in ``choices`` are different from each other
     (``duplicate-choice``), and the constants made from them are different
     too (``choice-constant-clash``), because a name is turned into a C constant
     by writing it in upper case and replacing each hyphen by an underscore.
     ``a-b`` and ``a_b``, or ``Fast`` and ``fast``, would give the same constant.

   The enumeration of a choice has the tag ``<prefix>_<field>``, and its
   constants are ``<PREFIX>_<FIELD>_<CHOICE>``, where ``<field>`` is the field
   name of the option (SWR-109), with the namespace in front for an imported
   option. The exact spelling is given when the C generator is designed.

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

All are errors of the validator and have exit status 1.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Class
     - Cause
   * - ``unknown-type``
     - The value of ``type`` is not a name of DD-009.
   * - ``missing-key``
     - A key that the type requires is missing; the report names it.
   * - ``key-not-for-type``
     - A key that the type does not use.
   * - ``bound-out-of-range``
     - ``min``, ``max``, ``min-length`` or ``max-length`` outside the range of
       the type, or ``max-length`` or ``min-length`` below 0.
   * - ``min-above-max``
     - A minimum above its maximum.
   * - ``choices-empty``
     - ``choices`` is an empty list.
   * - ``duplicate-choice``
     - Two equal names in ``choices``.
   * - ``choice-constant-clash``
     - Two names that give the same C constant.
   * - ``bad-default``
     - A default of the wrong kind or outside the rules of its option.
   * - ``flag-default-true``
     - A ``flag`` whose default is ``true``.
   * - ``flag-positional``
     - A positional parameter of the type ``flag``.

5. Options and positional parameters
------------------------------------

An ``option`` block describes one option and a ``positional`` block one
positional parameter. Both use the type keys of section 4. This section gives
the other keys. The rules are checked by the validator unless the text says that
the reader checks them.

.. dd:: Names, short names and help of an option
   :id: DD-011
   :status: approved
   :implements: SWR-027; SWR-028; SWR-039; SWR-078; SWR-109; SWR-110

   The name in ``option <name>`` is the long name, written ``--name`` on the
   command line. It is a name (DD-002) and so contains no period. A hyphen in it
   becomes an underscore in the field name (SWR-109).

   The keys that belong only to an option are:

   .. list-table::
      :header-rows: 1
      :widths: 18 14 68

      * - Key
        - Value
        - Meaning
      * - ``short``
        - string
        - The short name, written ``-x``. Exactly one character, which is an
          ASCII letter or digit. Optional. Not allowed in an imported file.
      * - ``help``
        - string
        - The help text. Required, not empty. It is shown in the help text and
          in the Markdown reference.

   The long name ``help`` and the short name ``h`` are reserved for the help
   request (SWR-085), and the long name ``config-file`` and the short name ``C``
   for the configuration file (DD-007). All of them are the error
   ``reserved-option-name``. Two options with the same long name are
   ``duplicate-option-name``, and two with the same short name are
   ``duplicate-short-name``. A short name that is not one ASCII letter or digit
   is ``bad-short-name``. A ``short`` key in an imported file is
   ``short-in-import``.

   An option of an imported file is written ``--<namespace>.<name>`` on the
   command line (SWR-078). The schema writes its name without the namespace.

.. dd:: Presence and counts
   :id: DD-012
   :status: approved
   :implements: SWR-021; SWR-022; SWR-035; SWR-039; SWR-139; SWR-140

   These keys apply to options and to positional parameters.

   .. list-table::
      :header-rows: 1
      :widths: 18 14 68

      * - Key
        - Value
        - Meaning
      * - ``required``
        - boolean
        - ``true`` if the item must appear. Default ``false``.
      * - ``repeatable``
        - boolean
        - ``true`` if the item may appear more than once. Default ``false``.
      * - ``max-count``
        - integer
        - The most occurrences. Only with ``repeatable = true``, and required
          then. At least 1.
      * - ``min-count``
        - integer
        - The fewest occurrences. Only with ``repeatable = true`` and
          ``required = true``. At least 1, at most ``max-count``. Default 1.
      * - ``default``
        - value
        - See below.

   An item that is not repeatable has the largest count 1. ``min-count`` refines
   ``required``: a required item that is repeatable appears at least
   ``min-count`` times, and a repeatable item that is not required may appear
   not at all.

   The rules for ``default`` (SWR-039):

   * A required item has no ``default`` (``required-with-default``).
   * An item that is not required and not repeatable has a ``default`` that is a
     single value of its type (``missing-default``). This holds for a flag too:
     its default is written ``default = false`` (DD-010).
   * An item that is repeatable and not required has a ``default`` that is a
     list of values of its type, which may be empty (``missing-default``). The
     list has at most ``max-count`` values. Every value follows the rules of the
     type of the item (``bad-default``).

   A key that the item cannot use is ``key-needs-repeatable`` for ``max-count``
   and ``min-count`` without ``repeatable = true``, ``min-count-needs-required``
   for ``min-count`` without ``required = true``. A repeatable item without
   ``max-count`` is ``missing-max-count``. A count below 1 is ``bad-count``, and
   a ``min-count`` above ``max-count`` is ``min-count-above-max``. A list longer
   than ``max-count`` is ``default-list-too-long``.

.. dd:: Conflicts and dependencies
   :id: DD-013
   :status: approved
   :implements: SWR-023; SWR-024; SWR-039; SWR-080

   Two keys relate an option to other options. Both are lists of references to
   options, never to positional parameters.

   .. list-table::
      :header-rows: 1
      :widths: 18 14 68

      * - Key
        - Value
        - Meaning
      * - ``conflicts``
        - list of references
        - The option cannot appear together with any of these (SWR-023).
      * - ``depends-on``
        - list of references
        - The option can appear only if every one of these appears (SWR-024).

   A reference is the long name of an option of the same file, for example
   ``json-out``, or, in the top-level file only, the namespace and the long name
   of an option of an imported file, for example ``net.port`` (SWR-080). In an
   imported file a reference with a namespace is ``reference-outside-file``. A
   reference to a name that is not an option of the file is
   ``unknown-option-reference``. An option that names itself is
   ``self-reference``. Two options of which one lists the other in ``conflicts``
   and the other lists it in ``depends-on``, or the same option in both lists,
   are ``conflict-and-dependency``.

   A conflict holds in both directions: it is enough that one of the two options
   names the other.

.. dd:: Positional parameters
   :id: DD-014
   :status: approved
   :implements: SWR-032; SWR-039; SWR-077; SWR-139; SWR-140

   A ``positional`` block has the type keys of section 4, the keys ``required``,
   ``repeatable``, ``min-count``, ``max-count`` and ``default`` of DD-012 and the
   key ``help`` of DD-011. It has no ``short``, ``conflicts`` or ``depends-on``.
   The name is used for the field and in the help text and the Markdown
   reference. It is not written on the command line.

   The positional parameters are assigned in the order of their blocks
   (SWR-032). Only the last may be repeatable; another one that is repeatable is
   ``repeatable-not-last``. A required positional parameter that follows one that is not required is
   ``required-after-optional`` (SWR-140); the report names both. A positional parameter of the type ``flag`` is
   ``flag-positional`` (DD-009). An imported file with a ``positional`` block is
   ``positional-in-import``, and one with an ``import`` statement is
   ``import-in-import``.

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

All are errors of the validator and have exit status 1.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Class
     - Cause
   * - ``missing-help``
     - An option or positional parameter without a ``help`` text, or with an
       empty one.
   * - ``reserved-option-name``
     - The long name ``help`` or ``config-file``, or the short name ``h`` or
       ``C``.
   * - ``duplicate-option-name``
     - Two options with the same long name in one file.
   * - ``duplicate-short-name``
     - Two options with the same short name.
   * - ``bad-short-name``
     - A short name that is not one ASCII letter or digit.
   * - ``short-in-import``
     - A ``short`` key in an imported file.
   * - ``required-with-default``
     - A required item with a ``default``.
   * - ``missing-default``
     - An item that is not required and has no ``default``.
   * - ``key-needs-repeatable``
     - ``max-count`` or ``min-count`` without ``repeatable = true``.
   * - ``min-count-needs-required``
     - ``min-count`` without ``required = true``.
   * - ``missing-max-count``
     - A repeatable item without ``max-count``.
   * - ``bad-count``
     - A ``min-count`` or ``max-count`` below 1.
   * - ``min-count-above-max``
     - A ``min-count`` above its ``max-count``.
   * - ``default-list-too-long``
     - A default list with more values than ``max-count``.
   * - ``unknown-option-reference``
     - A reference in ``conflicts`` or ``depends-on`` that names no option.
   * - ``reference-outside-file``
     - A reference with a namespace in an imported file.
   * - ``self-reference``
     - An option that names itself.
   * - ``conflict-and-dependency``
     - The same pair of options, or the same option, in both a conflict and a
       dependency.
   * - ``repeatable-not-last``
     - A repeatable positional parameter that is not the last.
   * - ``required-after-optional``
     - A required positional parameter after one that is not required.
   * - ``positional-in-import``
     - A ``positional`` block in an imported file.
   * - ``import-in-import``
     - An ``import`` statement in an imported file.

6. Imports
----------

A top-level schema can import other schema files. The options of an imported
file become options of the generated parser under a namespace that the top-level
schema chooses (SWR-077).

.. dd:: The import statement
   :id: DD-015
   :status: approved
   :implements: SWR-040; SWR-077; SWR-078; SWR-137

   An import is one statement on one line:

   .. code-block:: text

      import "common/net.cf" as net

   The string is the path of the file and the name after ``as`` is the
   namespace. There are no other parts. The path is resolved as AD-14 says: it
   is read relative to the directory of the file that contains the import,
   joined to it as text, with ``/`` as the separator, ``..`` allowed, and
   without any search or canonicalisation. The namespace is a name (DD-002), so
   it has no period. A hyphen in it becomes an underscore in the field name that
   holds the options of the import (SWR-109), and on the command line the
   namespace is written as the schema writes it (SWR-078).

   The validator checks the import statements of the top-level file, in the order
   of the file:

   * The path is not empty, does not begin with ``/``, is not longer than
     ``MAX_IMPORT_PATH_BYTES`` and does not name a directory.
   * The file can be opened and read. If it cannot, the error is reported at the
     line of the import, with exit status 1 (SWR-040, AD-14).
   * The namespace differs from every other namespace of the schema. Two
     namespaces are equal when their field names are equal, so ``a-b`` and
     ``a_b`` are one namespace.
   * The namespace is not a keyword of C or C++ and is not the field name of an
     option or a positional parameter of the top-level file (SWR-110). A keyword is the error ``reserved-word`` of DD-018.

   The same file may be imported twice under two namespaces. cliforge does not
   decide whether two paths name one file (AD-14).

.. dd:: Imported files
   :id: DD-016
   :status: approved
   :implements: SWR-039; SWR-040; SWR-079; SWR-080; SWR-081

   An imported file is read with the same rules as the top-level file, starting
   with the version line. It may contain ``option`` blocks only. A ``settings``
   block, a ``positional`` block or an ``import`` statement in an imported file
   is an error, as DD-008, DD-014 and this section give them.

   Because an imported file cannot import, a cycle can only be a file that
   imports itself, and that file is an imported file with an ``import``
   statement. The error ``import-in-import`` therefore covers the import cycle of
   SWR-040. It is reported at the line of the statement in the imported file.

   The options of an imported file follow the rules of options of section 4 and
   section 5, with these differences:

   * They have no short name (``short-in-import``).
   * ``conflicts`` and ``depends-on`` may name only options of the same file,
     without a namespace (``reference-outside-file``).
   * Their values are stored in a part of the caller's structure that belongs to
     the namespace, so that two files may use the same option names (SWR-081).

   The top-level file may name an option of an imported file in ``conflicts`` or
   ``depends-on`` with the namespace, as in ``net.port`` (DD-013, SWR-080).

   The options are ordered for the reports of SWR-026 as SWR-079 says: those of
   the top-level file in the order of the file, then those of each import in the
   order of the imports, each in the order of its own file.

   The field-name rules of SWR-110 for the options and positional parameters of a
   file, and the clash of enumeration names, are checked for the whole schema and
   are described in section 7.

.. dd:: Limits of imports
   :id: DD-017
   :status: approved
   :implements: SWR-044; SWR-137

   .. list-table::
      :header-rows: 1
      :widths: 30 20 50

      * - Limit
        - Proposed value
        - What it limits
      * - ``MAX_IMPORT_PATH_BYTES``
        - 256
        - The path string of one import, in bytes.

   ``MAX_IMPORTS`` (DD-006) limits the number of imports. The proposed values are
   fixed when the arena is sized (AD-09).

Errors of this section
~~~~~~~~~~~~~~~~~~~~~~

All are errors of the validator and have exit status 1. The errors of imported
files that are named in sections 3 and 5 (``settings-in-import``,
``positional-in-import``, ``import-in-import``, ``short-in-import``,
``reference-outside-file``) belong to this section as well.

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Class
     - Cause
   * - ``import-path-empty``
     - The path of an import is the empty string.
   * - ``import-path-absolute``
     - The path begins with ``/``.
   * - ``import-path-too-long``
     - The path is over ``MAX_IMPORT_PATH_BYTES``.
   * - ``import-path-directory``
     - The path names a directory.
   * - ``import-unreadable``
     - The file does not exist or cannot be read.
   * - ``duplicate-namespace``
     - Two imports with namespaces that give the same field name.
   * - ``namespace-field-clash``
     - A namespace equal to the field name of an option or a positional
       parameter of the top-level file.

7. Checks across the schema and the error report
------------------------------------------------

Section 7 gives the checks that look at the whole schema, the order in which
cliforge runs all checks, and the form of the error report (SWR-041).

.. dd:: Names in the generated code
   :id: DD-018
   :status: approved
   :implements: SWR-110; SWR-109; SWR-107

   The validator forms the field name of every option and positional parameter
   as SWR-109 says (each hyphen becomes an underscore) and the field name of
   every namespace, and then checks them. All the checks below are made on the
   whole schema after the checks of the single files.

   * **Reserved words.** A field name of an option or a positional parameter, or
     a namespace name, that is a keyword of C or of C++, including the
     alternative tokens of C++, is ``reserved-word``. The list of words is part
     of the design of the validator and is checked against the standards.
   * **Same field name.** Two options or positional parameters of one file with
     the same field name are ``duplicate-field-name``; for two options with the
     same long name the error is ``duplicate-option-name`` (DD-011) only.
   * **Names the parser adds.** A field name that is ``help_requested``, or is
     the name ``f`` of another field followed by ``_present`` or ``_count``, is
     ``field-name-clash``.
   * **Namespaces.** A namespace equal to the field name of an option or a
     positional parameter of the top-level file is ``namespace-field-clash``
     (DD-015).
   * **Enumeration names.** Two options of the type choice, in one file or in
     different namespaces, whose enumeration tags or constants would be equal
     are ``enum-name-clash``. The rule for forming the names is given with the
     design of the C generator.

   The report names the two items and the line of the first one.

.. dd:: Order of the checks
   :id: DD-019
   :status: approved
   :implements: SWR-038; SWR-039; SWR-040; SWR-041; SWR-042; SWR-043

   cliforge runs the checks in this order, and the order is fixed:

   1. **The reader**, on the top-level file and then on every imported file that
      could be read, in the order of the imports. It reports the errors of
      sections 1 and 2. If any file has such an error, cliforge reports them and
      stops with exit status 1, and the validator does not run (ARC-006).
   2. **The settings** of the top-level file (DD-008).
   3. **The imports** of the top-level file, in order (DD-015).
   4. **The items of each file**, the top-level file first and then each
      imported file in the order of the imports. In a file, in the order of the
      file: the names, short names and help of an option (DD-011), the type and
      its keys (DD-009, DD-010), presence, counts and defaults (DD-012),
      positional parameters (DD-014), then conflicts and dependencies (DD-013).
   5. **The names of the whole schema** (DD-018).

   If the validator finds no error, it produces the checked model. If the
   validator finds an error, no later stage runs, and cliforge writes no file
   in the output directory (SWR-042).

   The exit status is 1 for every error of this document. A top-level schema
   file that cannot be read has the status 3, and no error of this document
   (SWR-103).

.. dd:: The error report
   :id: DD-020
   :status: approved
   :implements: SWR-041; SWR-044; SWR-046

   cliforge writes the report to the standard error stream, one line for each
   error, in this form:

   .. code-block:: text

      <file>:<line>: error [<class>]: <reason>

   ``<file>`` is the path of the file as cliforge read it, which is the path of
   the command line for the top-level file and the joined path of AD-14 for an
   imported file. ``<line>`` is the line number of DD-001. ``<class>`` is a name
   from the tables of this document. ``<reason>`` is text that names the item
   and the rule, as the tables say. The class name is the stable part of the
   line. The wording of the reason may change in a minor release.

   The line of an error is the line of the entry that is wrong, or the line of
   the header of the block if the whole block is wrong or an entry is missing.
   For two items that clash, it is the line of the later one, and the reason
   names the line of the other.

   The errors are sorted by file name, compared byte by byte, then by line
   number, and for equal lines in the order of the checks of DD-019. The sort is
   stable and does not depend on the order of the arena (AD-11).

   cliforge stops collecting errors when it has ``MAX_ERRORS`` of them, counted
   in the order in which the checks find them. It then sorts and reports those.
   If it stopped, the last line says ``further errors exist (limit
   MAX_ERRORS)``. Which errors are reported when the limit is reached therefore
   follows the order of DD-019 and not the order of the file. The last line of
   the report otherwise gives the number of errors.

   .. list-table::
      :header-rows: 1
      :widths: 28 22 50

      * - Limit
        - Proposed value
        - What it limits
      * - ``MAX_ERRORS``
        - 100
        - The number of errors that cliforge collects and reports.

   A warning has no place in v1, because no feature is deprecated yet (SWR-092).

Index of error classes
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1
   :widths: 14 86

   * - Section
     - Classes
   * - 1
     - ``file-too-large``, ``invalid-utf8``, ``byte-order-mark``,
       ``control-character``, ``line-too-long``, ``name-too-long``,
       ``unterminated-string``, ``bad-escape``, ``string-too-long``,
       ``bad-integer``, ``unexpected-character``
   * - 2
     - ``expected-token``, ``missing-schema-version``,
       ``unsupported-schema-version``, ``unknown-item``, ``missing-name``,
       ``duplicate-settings``, ``unknown-key``, ``duplicate-key``,
       ``wrong-value-kind``, ``mixed-list``, ``limit-exceeded``
   * - 3
     - ``prefix-empty``, ``prefix-bad-character``, ``prefix-too-long``,
       ``prefix-reserved``, ``bad-layer-setting``, ``reserved-option-name``,
       ``template-without-config-file``, ``template-name-empty``,
       ``template-name-separator``, ``template-name-too-long``,
       ``template-name-clash``, ``settings-in-import``
   * - 4
     - ``unknown-type``, ``missing-key``, ``key-not-for-type``,
       ``bound-out-of-range``, ``min-above-max``, ``choices-empty``,
       ``duplicate-choice``, ``choice-constant-clash``, ``bad-default``,
       ``flag-default-true``, ``flag-positional``
   * - 5
     - ``missing-help``, ``duplicate-option-name``, ``duplicate-short-name``,
       ``bad-short-name``, ``short-in-import``, ``required-with-default``,
       ``missing-default``, ``key-needs-repeatable``,
       ``min-count-needs-required``, ``missing-max-count``, ``bad-count``,
       ``min-count-above-max``, ``default-list-too-long``,
       ``unknown-option-reference``, ``reference-outside-file``,
       ``self-reference``, ``conflict-and-dependency``,
       ``repeatable-not-last``, ``required-after-optional``,
       ``positional-in-import``, ``import-in-import``
   * - 6
     - ``import-path-empty``, ``import-path-absolute``,
       ``import-path-too-long``, ``import-path-directory``,
       ``import-unreadable``, ``duplicate-namespace``,
       ``namespace-field-clash``
   * - 7
     - ``reserved-word``, ``duplicate-field-name``, ``field-name-clash``,
       ``enum-name-clash``

Every class has at least one test in the tests of the reader and the validator
(SWR-038 to SWR-044), which are written in phase 5.
