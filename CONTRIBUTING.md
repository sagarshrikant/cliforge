# Contributing to cliforge

## Report a bug or ask for a feature

Open an issue and fill in the form. You do not need to implement anything.
A good issue has a minimal schema, the command line used, and what you expected.
For a feature, finish the sentence "Done when ..." with checks that can be tested.

The maintainer labels each issue `needs-info`, `accepted` or `declined`, with a
short reason. Bugs that affect the generated code are added to the known-issues list.

## Send a pull request

- Until 1.0.0, work and pull requests target the `v1` branch.
- Every requirement, design item and test has an ID and a trace link
  (STK, SWR, ARC, DD, UT, IT, ST). A test function is named
  `test_<UT|IT|ST>_<nnn>_<what>`, and its item in `docs/` links to what it verifies.
- Tests use cmocka 2.x. Code builds with `-Wall -Wextra -Wpedantic -Werror`.
- Do not add a dependency or tool without discussing it in an issue first.
- You must be able to explain every line you submit, including AI-assisted ones.

## Build and test

Everything runs in a container (Docker, or Podman with `CONTAINER_ENGINE=podman`):

```
scripts/dev.sh image   # build the image once
scripts/dev.sh build   # configure and build into build/
scripts/dev.sh test    # run the tests
scripts/dev.sh docs    # build the docs into build/docs
scripts/dev.sh trace   # check test names against the docs (run docs first)
```

The pull request checks run the same commands.
