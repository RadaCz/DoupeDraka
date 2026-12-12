#!/usr/bin/env python3
"""Validate JSON payload before parent CallDynamicTool → cursor.Task spawn.

The real spawn path is the IDE parent invoking CallDynamicTool; this repo only
documents and guards the expected shape so coordinators fail fast instead of
hitting platform errors like ``prompt undefined``.

Usage:
  python tools/validate_coordinator_task.py payload.json
  echo '{"namespace":"cursor","toolName":"Task","arguments":{...}}' | python tools/validate_coordinator_task.py -
  python tools/validate_coordinator_task.py --stdin

Exit 0 when valid; stderr + exit 1 on violation.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

IMPLEMENTATION_SUBAGENT_TYPES = frozenset(
    {
        "explore",
        "generalPurpose",
        "nightly-game-dev",
        "best-of-n-runner",
        "poteto-agent",
        "comment-sicko",
    }
)

REVIEW_SUBAGENT_TYPES = frozenset(
    {
        "bugbot",
        "security-review",
        "ci-investigator",
        "cursor-guide",
    }
)

ALL_SUBAGENT_TYPES = IMPLEMENTATION_SUBAGENT_TYPES | REVIEW_SUBAGENT_TYPES

TASK_TOOL = "Task"
CURSOR_NAMESPACE = "cursor"


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _extract_task_arguments(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize CallDynamicTool envelope or bare Task arguments."""
    if "arguments" in payload and (
        payload.get("toolName") == TASK_TOOL or payload.get("namespace") == CURSOR_NAMESPACE
    ):
        args = payload["arguments"]
        if not isinstance(args, dict):
            raise ValueError("CallDynamicTool.arguments must be a JSON object")
        return args
    if "prompt" in payload or "subagent_type" in payload or "description" in payload:
        return payload
    raise ValueError(
        "Expected CallDynamicTool envelope "
        '(namespace "cursor", toolName "Task", arguments {{...}}) '
        "or bare Task arguments with at least prompt/description"
    )


def validate_task_arguments(args: dict[str, Any]) -> list[str]:
    """Return human-readable errors (empty list = valid)."""
    errors: list[str] = []

    if not isinstance(args, dict):
        return ["arguments must be a JSON object, not {}".format(type(args).__name__)]

    if args == {}:
        errors.append("arguments must not be empty {} — include description, prompt, subagent_type, model")

    if not _is_non_empty_string(args.get("description")):
        errors.append("missing or empty required field: description (short 3–5 word title)")

    prompt = args.get("prompt")
    if prompt is None:
        errors.append("missing required field: prompt (subagent cannot see parent chat)")
    elif not _is_non_empty_string(prompt):
        errors.append("prompt must be a non-empty string (not whitespace)")

    subagent_type = args.get("subagent_type")
    if not _is_non_empty_string(subagent_type):
        errors.append("missing or empty required field: subagent_type")
    elif subagent_type not in ALL_SUBAGENT_TYPES:
        errors.append(
            f"unknown subagent_type {subagent_type!r} — "
            f"expected one of: {', '.join(sorted(ALL_SUBAGENT_TYPES))}"
        )

    resume = args.get("resume")
    if subagent_type in IMPLEMENTATION_SUBAGENT_TYPES and not resume:
        if not _is_non_empty_string(args.get("model")):
            errors.append(
                f"implementation subagent_type {subagent_type!r} requires explicit model "
                "(see .cursor/rules/subagent-model.mdc)"
            )

    return errors


def validate_payload(payload: Any) -> list[str]:
    if not isinstance(payload, dict):
        return [f"top-level JSON must be an object, got {type(payload).__name__}"]
    try:
        args = _extract_task_arguments(payload)
    except ValueError as exc:
        return [str(exc)]
    return validate_task_arguments(args)


def _load_json_from_stream(stream: Any) -> Any:
    raw = stream.read()
    if not raw.strip():
        raise ValueError("empty input")
    return json.loads(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate coordinator CallDynamicTool Task spawn JSON before invoke"
    )
    parser.add_argument(
        "path",
        nargs="?",
        help='JSON file path, or "-" for stdin (default when --stdin)',
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read JSON from stdin (use when piping coordinator payload)",
    )
    ns = parser.parse_args(argv)

    try:
        if ns.stdin or ns.path == "-" or (ns.path is None and not sys.stdin.isatty()):
            payload = _load_json_from_stream(sys.stdin)
        elif ns.path:
            with open(ns.path, encoding="utf-8") as fh:
                payload = json.load(fh)
        else:
            parser.error("provide a JSON file path, '-' or --stdin")
            return 2
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"coordinator-task validate: {exc}", file=sys.stderr)
        return 1

    errors = validate_payload(payload)
    if errors:
        print("coordinator-task validate FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        print(
            "\nMandatory shape: CallDynamicTool namespace=cursor, toolName=Task, "
            "arguments={{description, prompt, subagent_type, model}} — "
            "see .cursor/rules/task-spawn-require-prompt.mdc",
            file=sys.stderr,
        )
        return 1

    print("coordinator-task validate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())