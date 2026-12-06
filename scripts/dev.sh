#!/usr/bin/env bash
# Build and test cliforge inside the dev container.
#   scripts/dev.sh image   build the container image (once, or after Dockerfile changes)
#   scripts/dev.sh build   configure and build into build/
#   scripts/dev.sh test    run the tests with ctest
#   scripts/dev.sh docs    build the Sphinx docs into build/docs
#   scripts/dev.sh trace   check test names against the docs (run docs first)
#   scripts/dev.sh shell   open a shell in the container
# Use Podman with: CONTAINER_ENGINE=podman scripts/dev.sh build
set -eu

engine="${CONTAINER_ENGINE:-docker}"
image="cliforge-dev"
root="$(cd "$(dirname "$0")/.." && pwd)"

run() {
    extra=""
    if [ "$engine" = "podman" ]; then
        extra="--userns=keep-id"
    fi
    # shellcheck disable=SC2086
    "$engine" run --rm $extra -u "$(id -u):$(id -g)" -e HOME=/tmp \
        -v "$root:/work" -w /work "$image" "$@"
}

case "${1:-}" in
    image)
        "$engine" build -t "$image" -f "$root/docker/dev/Dockerfile" "$root"
        ;;
    build)
        run sh -c 'cmake -S . -B build -G Ninja && cmake --build build'
        ;;
    test)
        run ctest --test-dir build --output-on-failure
        ;;
    docs)
        run /opt/docs-venv/bin/sphinx-build -W docs build/docs
        ;;
    trace)
        run python3 scripts/check_trace.py build/docs/needs.json tests
        ;;
    shell)
        "$engine" run --rm -it -u "$(id -u):$(id -g)" -e HOME=/tmp \
            -v "$root:/work" -w /work "$image" bash
        ;;
    *)
        echo "usage: $0 image|build|test|docs|trace|shell" >&2
        exit 2
        ;;
esac
