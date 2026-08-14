#!/bin/sh
set -eu

RUFF_VERSION="0.16.3"
ROOT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TMP_DIR=$(mktemp -d "${TMPDIR:-/tmp}/polars-format.XXXXXX")
trap 'rm -rf "$TMP_DIR"' EXIT HUP INT TERM

cp "$ROOT_DIR/tests/fixtures/input.py" "$TMP_DIR/actual.py"

uvx "ruff@$RUFF_VERSION" check \
    --fix \
    --config "$ROOT_DIR/ruff.toml" \
    "$TMP_DIR/actual.py"

uvx "ruff@$RUFF_VERSION" format \
    --config "$ROOT_DIR/ruff.toml" \
    "$TMP_DIR/actual.py"

if ! cmp -s "$TMP_DIR/actual.py" "$ROOT_DIR/tests/fixtures/expected.py"; then
    echo "Formatted output differs from tests/fixtures/expected.py:" >&2
    diff -u "$ROOT_DIR/tests/fixtures/expected.py" "$TMP_DIR/actual.py" >&2 || true
    exit 1
fi

uvx "ruff@$RUFF_VERSION" format \
    --check \
    --config "$ROOT_DIR/ruff.toml" \
    "$ROOT_DIR/examples/after.py" \
    "$ROOT_DIR/tests/fixtures/expected.py"

uvx "ruff@$RUFF_VERSION" check \
    --config "$ROOT_DIR/ruff.toml" \
    "$ROOT_DIR/examples/after.py" \
    "$ROOT_DIR/tests/fixtures/expected.py"

echo "Formatting fixtures match Ruff $RUFF_VERSION."
