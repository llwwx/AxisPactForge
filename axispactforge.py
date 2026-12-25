"""Local-first project analysis and CLI."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "AxisPactForge"
TAGLINE = "Catch semantic shape mismatches even when tensor sizes happen to match."


def analyze(data, base_dir):
    c = data["contract"]
    if not isinstance(c, dict) or not c:
        raise ValueError("empty contract")

    def validate(v, symbolic):
        a = v["axes"]
        s = v["sizes"]
        d = v["dtype"]
        if (
            not isinstance(a, list)
            or not isinstance(s, list)
            or len(a) != len(s)
            or any(not isinstance(x, str) or not x for x in a)
            or len(set(a)) != len(a)
            or not isinstance(d, str)
            or not d
        ):
            raise ValueError("invalid axes")
        for x in s:
            if symbolic and isinstance(x, str) and x:
                continue
            integer(x, 1, 10**12)

    for v in c.values():
        validate(v, True)
    seen = set()
    out = []
    count = 0
    for r in rows(data, "samples"):
        k = r["id"]
        m = r["outputs"]
        if not isinstance(k, str) or not k or k in seen or not isinstance(m, dict):
            raise ValueError("invalid sample")
        seen.add(k)
        errors = []
        bindings = {}
        for n in sorted(c.keys() - m.keys()):
            errors.append({"output": n, "reason": "missing"})
        for n in sorted(m.keys() - c.keys()):
            errors.append({"output": n, "reason": "unexpected"})
        for n in sorted(c.keys() & m.keys()):
            spec = c[n]
            obs = m[n]
            validate(obs, False)
            if spec["dtype"] != obs["dtype"]:
                errors.append({"output": n, "reason": "dtype"})
            if spec["axes"] != obs["axes"]:
                errors.append({"output": n, "reason": "axes"})
                continue
            for a, s, v in zip(spec["axes"], spec["sizes"], obs["sizes"], strict=True):
                e = bindings.setdefault(s, v) if isinstance(s, str) else s
                if e != v:
                    errors.append(
                        {"output": n, "axis": a, "expected": e, "actual": v, "reason": "size"}
                    )
        count += len(errors)
        out.append({"id": k, "symbols": bindings, "errors": errors})
    if not out:
        raise ValueError("need samples")
    return report(not count, {"samples": len(out), "violations": count}, {"samples": out})


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
