# polars-format

Opinionated Ruff formatting for readable Polars pipelines.

`polars-format` is a Ruff preset and a documented style for Polars-heavy Python
projects. It is not a formatter implementation and does not rewrite the meaning
of Polars expressions.

## Philosophy

Generic Python formatters make decisions from Python syntax, usually optimizing
individual calls and parentheses. Polars code is often easier to scan when the
DataFrame or LazyFrame pipeline is treated as the main visual unit.

This project recommends:

- one DataFrame or LazyFrame operation per line for non-trivial pipelines;
- compact Polars expressions such as `pl.col("status")` where they fit;
- readable fluent chains over unnecessary expansion of short expressions;
- explicit parentheses around a multiline pipeline; and
- formatting-only changes, never Polars-specific semantic transformations.

Preferred:

```python
result = df.filter(pl.col("status") == "active").select("customer_id", "status")
```

Avoid manually expanding compact expressions:

```python
result = df.filter(pl.col("status") == "active").select("customer_id", "status")
```

The parentheses and line breaks in the preferred example are intentional style
choices. Ruff preserves and normalizes this shape where its formatter supports
it; the preset cannot force every pipeline into this shape automatically.

## Usage

[Install uv](https://docs.astral.sh/uv/getting-started/installation/), then copy
[`ruff.toml`](ruff.toml) into the root of your project. Format files with:

```sh
uvx ruff check --fix path/to/file.py
uvx ruff format path/to/file.py
```

To use the preset without copying it:

```sh
uvx ruff check --fix --config path/to/polars-format/ruff.toml path/to/file.py
uvx ruff format --config path/to/polars-format/ruff.toml path/to/file.py
```

For reproducible automation, pin Ruff explicitly. This repository's fixtures
currently target Ruff 0.16.3:

```sh
uvx ruff@0.16.3 check .
uvx ruff@0.16.3 format --check .
```

If Ruff is already installed, the equivalent command is `ruff format ...`.
Using `uvx` is the documented default so trying the preset does not require a
project dependency or global Ruff installation.

## What the preset controls

The canonical [`ruff.toml`](ruff.toml) selects a line length of 100 characters,
four-space indentation, double quotes, LF line endings, and Ruff's
magic-trailing-comma behavior. Ruff's isort fix requires two blank lines after
imports; `ruff format` alone accepts and preserves either one or two. Preview
formatting is enabled because Ruff's fluent-chain style places the value before
the first dot on its own line. Since preview output can change, the fixture test
pins the exact Ruff version.

The 100-character width is an opinionated project choice, not an official
Polars requirement. It keeps common `pl.col(...)` expressions compact while
still wrapping substantial DataFrame and LazyFrame pipelines. Pipeline layout
should not be forced indirectly by choosing an unnecessarily narrow width.

Ruff deliberately exposes only a small number of formatting options. There is
no Polars-aware option for “one DataFrame operation per line.” In practice, the
style therefore combines:

1. the checked-in Ruff configuration;
2. author-supplied parentheses and fluent-chain line breaks; and
3. examples and fixtures documenting shapes that Ruff preserves.

See [`examples/before.py`](examples/before.py) and
[`examples/after.py`](examples/after.py) for `filter`/`select`, `with_columns`,
`group_by`/`agg`, `join`, and LazyFrame examples. The pair is a style
comparison, not a claim that Ruff transforms every `before.py` layout into
`after.py` automatically.

## Ruff limitation: syntax is not Polars semantics

Ruff formats fluent chains from their syntax. It does not know that `pl` is
normally a module alias while `df` is a DataFrame value. A general fluent-chain
rule capable of producing:

```python
(df.filter(pl.col("status") == "active").select("status"))
```

could also split module access into an undesirable shape such as:

```python
pl
.col("status")
```

The preset cannot configure a distinction between those cases. Consequently,
`polars-format` documents the desired style without claiming semantic awareness
or applying an AST transformation. Code that requires an exact layout can use
Ruff's supported `# fmt: off` and `# fmt: on` suppression comments sparingly.

## Tests

Run the executable fixture contract with:

```sh
sh tests/test_format.sh
```

The script applies `ruff check --fix` and `ruff format` to a temporary copy of
`tests/fixtures/input.py` with the pinned Ruff release, then compares it
byte-for-byte with `expected.py` using `cmp`. If
they differ, it prints a unified `diff`. It then runs `ruff format --check` on
`examples/after.py` and the expected output. This verifies that Ruff preserves
the documented preferred example and that the golden output is idempotent. The
script never modifies the checked-in fixtures. This repository's local
`.ruff.toml` extends the distributable preset and excludes `input.py` and
`before.py`, so running `ruff format .` does not destroy intentionally
unformatted test and comparison inputs. Consumers only need to copy
`ruff.toml`; the local wrapper is not part of the preset.

The golden fixture covers whitespace and quote normalization, compact
expressions, `with_columns`, `group_by`/`agg`, joins, conditional expressions,
and the current module-alias split limitation. It intentionally records Ruff's
actual output, including output that is not the ideal Polars style.

When intentionally upgrading Ruff, update `RUFF_VERSION`, re-run the test, and
review any fixture diff as a formatting-specification change. In particular,
preview formatting changes must not be accepted as routine dependency updates.

## Scope

This repository contains only:

- an opinionated Ruff configuration for Polars-heavy projects;
- examples of the recommended style;
- executable fixtures documenting Ruff's behavior; and
- documentation of desired styles Ruff cannot express through configuration.

It does not parse Polars code, reorder operations, alter expressions, or promise
that generic Python syntax can be classified as a DataFrame pipeline.

## License

MIT. See [`LICENSE`](LICENSE).
