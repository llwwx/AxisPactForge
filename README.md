# AxisPactForge

**Catch semantic shape mismatches even when tensor sizes happen to match.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Validate named output axes, data types and globally shared symbolic size bindings within each sample. Report exact tensor and axis failures, plus absent and unexpected outputs.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
axispactforge examples/clean.json
axispactforge examples/flagged.json --json
```

Or run without installing: `python axispactforge.py examples/clean.json`.

## Input contract

contract: map name to {axes:[names],sizes:[positive integer or symbolic string],dtype}; samples: id and outputs with axes, integer sizes and dtype. Symbolic sizes bind per sample across outputs. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from axispactforge import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
samples: 1
violations: 0
exit: 0
```
### Flagged fixture

```text
samples: 1
violations: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Axis labels must originate from the actual adapter; shape alone cannot infer semantic ordering. Strict output inventory.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
