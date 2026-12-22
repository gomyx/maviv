# maviv

Unit conversion checker CLI: maviv reads source code and configuration and flags numbers whose names promise one unit while the arithmetic delivers another.

## The class of bug

`timeout_ms = 30` gives a request thirty milliseconds when the author meant thirty seconds. A field called `max_size_mb` is multiplied by 1000 in one module and 1024 in the next. Nothing crashes during development, because local calls are fast and local files are small.

## Running it

```sh
maviv src/ config/
```

```
src/client.py:22   timeout_ms = 30        suspiciously small for milliseconds
src/upload.py:61   size_mb * 1000         elsewhere this project uses 1024
config/app.toml:9  retention_days = 86400 looks like seconds
src/bill.js:104    cents + dollars        adding two different units
```

## How it reasons

Suffixes and prefixes in identifiers are read as unit hints: `_ms`, `_sec`, `_bytes`, `_kib`, `_pct`, `_cents` and a few dozen more. The tool then follows simple assignments and arithmetic within a function. Adding or comparing two different units is reported outright. Magnitude warnings are softer and depend on plausible ranges, which you can edit.

## Teaching it your names

Add a `maviv.units` file:

```
alias  ttl      seconds
alias  px       pixels
range  seconds  retry_*   0.1 .. 300
ignore legacy/**
```

The `range` line narrows the expectation for names matching a pattern, which removes most false alarms in code with unusual but correct values.

## Install

Build with `stack install`. Python, JavaScript, TypeScript, Go and TOML are understood. The parser is tolerant: a file with a syntax error is analysed up to the failing line and then noted.

## Options

| Option | Effect |
|---|---|
| `--strict` | treat magnitude warnings as errors |
| `--explain 22` | show how a unit was inferred for a line |
| `--changed` | only files that differ from the main branch |
| `--list-units` | print every recognised suffix |

`--explain` is the one to reach for when a finding surprises you. It prints the chain of assignments, so you can see whether the tool or the name is at fault. Often the name is.

## Exit status

0 quiet, 1 warnings, 2 definite unit mixing.

## Limits

Values that cross a function boundary lose their hint unless the parameter is named informatively. Numbers from a database or an API carry whatever unit the other side chose, and no local reading can verify that. A codebase whose variables are called `t` and `n` gives the analysis nothing to work with. Wrapping quantities in real types, where your language allows it, is a stronger guarantee than any naming convention, and maviv stays quiet about values held in such types.

## A first pass

Expect a few dozen findings on a mature project. Fix the mixed unit errors immediately, then walk through the magnitude warnings and rename rather than suppress where you can, since a clearer name helps the next reader as much as the tool.

## In review

Run it with `--changed` on each branch. A new finding next to code someone has just written is easy to discuss and usually takes a minute to settle, whereas the same finding two years later needs an afternoon of reading to decide which side of the calculation was meant.
