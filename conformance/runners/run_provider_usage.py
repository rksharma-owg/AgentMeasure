#!/usr/bin/env python3
"""Run provider-stream usage conformance vectors.

The runner intentionally models only the evidence boundary: prompt-side usage
must be present in the provider's message_start event. It does not infer input
usage from the output delta and does not add cache buckets to input totals.
"""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VECTOR = ROOT / "conformance" / "vectors" / "anthropic-stream-usage.json"


def _usage_from_stream(lines: list[str]) -> tuple[dict, dict]:
    event = ""
    start_usage = {}
    delta_usage = {}
    for line in lines:
        if line.startswith("event:"):
            event = line.split(":", 1)[1].strip()
        elif line.startswith("data:"):
            payload = json.loads(line.split(":", 1)[1].strip())
            usage = payload.get("message", {}).get("usage", {})
            if event == "message_start":
                start_usage = usage
            elif event == "message_delta":
                delta_usage = usage
    return start_usage, delta_usage


def _check(vector: dict) -> bool:
    start, delta = _usage_from_stream(vector["input"]["sse"])
    expect = vector["expect"]
    has_input = any(start.get(name, 0) > 0 for name in (
        "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    verdict = "PASS" if has_input else "FAIL"
    if verdict != expect["verdict"] or expect["check"] != "input-usage-present":
        return False
    if verdict == "PASS":
        return all(start.get(name) == expect[name] for name in (
            "input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens")) and delta.get("output_tokens") == expect["output_tokens"]
    return "prompt-side input bucket" in expect["reason"]


def main() -> int:
    data = json.loads(VECTOR.read_text(encoding="utf-8"))
    failed = 0
    for vector in data["vectors"]:
        ok = _check(vector)
        print(f"  {'✓' if ok else '✗'} [Anthropic stream usage] {vector['id']}")
        failed += not ok
    total = len(data["vectors"])
    print(f"\n{total - failed}/{total} provider usage vectors PASS")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
