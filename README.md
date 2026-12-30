<div align="center">

<img src="assets/banner.svg" alt="AxisPactForge · A shared batch of three falls outside the allowed even sizes" width="100%">

**Check shared tensor shapes, axis names and dtypes against dynamic device constraints before inference.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/AxisPactForge/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

A model and its mask can agree on the batch size and still fail on the target device. Check **the allowed values** as well as equality across outputs.

## One minute · A consistent batch can still break a device kernel

Logits and mask agree on `B = 3`. The runtime accepts only even batches from 2 through 8. Set `"symbol_rules":{"B":{"min":2,"max":8,"multiple_of":2}}` to catch the incompatibility.

Run from the checkout with Python 3.11+. No install needed.

```bash
python axispactforge.py examples/batch_alignment.json --json
```

[Input](examples/batch_alignment.json) · [Full report](examples/batch_alignment.report.json) · Exit `1` · `details.samples[0].errors`

```json
[{"symbol": "B", "actual": 3, "min": 2, "max": 8, "multiple_of": 2, "reason": "symbol_rule"}]
```

Each rule names a symbol in `contract`. Inclusive `min`, `max` and `multiple_of` default to 1, 10¹² and 1. Use at least one of them. An impossible rule is an input error. Each sample checks the first binding of each symbol once. Inconsistent uses still produce separate size errors. This checks declared metadata only.

<img src="assets/demo.svg" alt="batch_alignment.json · AxisPactForge terminal output and exit 1" width="100%">

## Why AxisPactForge?

- Square tensors hide a transpose.
- A mask carries a different batch size.
- An export changes the output dtype.

<img src="assets/concept.svg" alt="A shared batch of three falls outside the allowed even sizes" width="100%">

The symbol `B` is shared. Two outputs reveal **one** device constraint violation. The compatible batch sizes are `2, 4, 6, 8`.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python axispactforge.py examples/clean.json
python -m pip install .
axispactforge examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
axispactforge examples/flagged.json
```

## How it works

Compare each sample with the complete output inventory. Missing and extra outputs, dtype changes and axis mismatches are reported separately. For matching axes, the first occurrence of a symbolic size binds its value across all outputs in that sample. The next sample starts with fresh bindings.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from axispactforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["samples"][0]["outputs"]["mask"]["sizes"][0] = 2
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "samples": 1,
  "violations": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
axispactforge examples/clean.json --json > report.json
```

## Input and output

`contract` maps output names to `axes`, `sizes` and `dtype`. Axis names must be unique within a tensor and align one-to-one with sizes. Each `samples` entry has a unique `id` and `outputs`. Measured sizes are integers from 1 to 10¹². Contract sizes also accept nonempty symbolic strings.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `contract` | object (2) | object (1) |
| `samples` | array (1) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `samples` | `1` | `1` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
axispactforge [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Use labels from the actual adapter. Equal dimensions can hide a transpose, so shape alone cannot identify axis semantics.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
