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
from pathlib import Path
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

# Task fields that must live under CallDynamicTool.arguments — never on the envelope.
TASK_ARGUMENT_FIELD_NAMES = frozenset(
    {
        "description",
        "prompt",
        "model",
        "subagent_type",
        "resume",
        "run_in_background",
        "file_attachments",
        "environment",
        "cloud_base_branch",
        "interrupt",
    }
)


def make_call_dynamic_tool_envelope(task_arguments: dict[str, Any]) -> dict[str, Any]:
    """Wrap bare Task arguments in the CallDynamicTool shape parents must invoke."""
    if not isinstance(task_arguments, dict):
        raise TypeError("task_arguments must be a dict")
    return {
        "namespace": CURSOR_NAMESPACE,
        "toolName": TASK_TOOL,
        "arguments": dict(task_arguments),
    }


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_file_prompt_ref(value: Any) -> bool:
    return isinstance(value, str) and value.startswith("$file:")


def _validate_prompt_value(prompt: Any, *, repo_root: Path | None = None) -> list[str]:
    """Prompt must be non-empty string or resolvable ``$file:`` reference."""
    errors: list[str] = []
    if prompt is None:
        errors.append(
            "missing required field: prompt (subagent cannot see parent chat; "
            "omitting it yields platform ``prompt undefined``)"
        )
        return errors
    if not isinstance(prompt, str):
        errors.append(
            f"prompt must be a string, got {type(prompt).__name__} "
            "(platform expects plain text, not JSON null/object)"
        )
        return errors
    if _is_file_prompt_ref(prompt):
        root = repo_root or Path(__file__).resolve().parents[1]
        raw = prompt[len("$file:") :].strip()
        if not raw:
            errors.append("prompt $file: reference has empty path")
            return errors
        path = Path(raw)
        if not path.is_absolute():
            path = (root / path).resolve()
        if not path.is_file():
            errors.append(f"prompt $file: path does not exist or is not a file: {path}")
            return errors
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"prompt $file: cannot read {path}: {exc}")
            return errors
        if not text.strip():
            errors.append(f"prompt $file: file is empty: {path}")
        return errors
    if not prompt.strip():
        errors.append(
            "prompt must be a non-empty string (not whitespace) — "
            "empty prompt yields platform ``prompt undefined``"
        )
    return errors


def _envelope_field_errors(payload: dict[str, Any]) -> list[str]:
    """Detect Task fields on the wrong JSON level (causes platform ``prompt undefined``)."""
    errors: list[str] = []
    is_tool_call = (
        payload.get("namespace") == CURSOR_NAMESPACE and payload.get("toolName") == TASK_TOOL
    )
    if not is_tool_call:
        return errors

    misplaced = sorted(TASK_ARGUMENT_FIELD_NAMES & set(payload.keys()))
    if misplaced:
        errors.append(
            "Task fields on CallDynamicTool envelope (must be inside arguments only): "
            + ", ".join(misplaced)
            + " — nesting mistake often yields platform error ``prompt undefined``"
        )

    args = payload.get("arguments")
    if args is None and misplaced:
        errors.append('missing required key: arguments {{ "description", "prompt", ... }}')
    elif isinstance(args, dict) and args == {} and misplaced:
        errors.append(
            "arguments is empty {} but Task fields appear on envelope — "
            "move description/prompt/subagent_type/model into arguments"
        )
    return errors


def _extract_task_arguments(
    payload: dict[str, Any], *, allow_bare: bool
) -> tuple[dict[str, Any], list[str]]:
    """Return Task arguments dict and envelope-level errors."""
    envelope_errors = _envelope_field_errors(payload)
    if envelope_errors:
        return {}, envelope_errors

    ns = payload.get("namespace")
    tool = payload.get("toolName")
    if ns is not None or tool is not None:
        envelope_errors: list[str] = []
        if ns != CURSOR_NAMESPACE:
            envelope_errors.append(
                f'invalid namespace {ns!r} — CallDynamicTool must use namespace "cursor"'
            )
        if tool != TASK_TOOL:
            envelope_errors.append(f'invalid toolName {tool!r} — must be "Task"')
        if envelope_errors:
            return {}, envelope_errors

    if ns == CURSOR_NAMESPACE and tool == TASK_TOOL:
        args = payload.get("arguments")
        if args is None:
            return {}, ['missing required key: arguments on CallDynamicTool envelope']
        if not isinstance(args, dict):
            raise ValueError("CallDynamicTool.arguments must be a JSON object")
        return args, []

    if "prompt" in payload or "subagent_type" in payload or "description" in payload:
        if allow_bare:
            return payload, []
        return {}, [
            "payload is bare Task arguments (missing CallDynamicTool envelope). "
            "Wrap with make_call_dynamic_tool_envelope() or write "
            '{ "namespace": "cursor", "toolName": "Task", "arguments": { ... } } — '
            "do not pass description/prompt at CallDynamicTool top level"
        ]

    raise ValueError(
        "Expected CallDynamicTool envelope "
        '(namespace "cursor", toolName "Task", arguments {{...}}) '
        "with description, prompt, subagent_type inside arguments"
    )


def validate_task_arguments(
    args: dict[str, Any], *, repo_root: Path | None = None
) -> list[str]:
    """Return human-readable errors (empty list = valid)."""
    errors: list[str] = []

    if not isinstance(args, dict):
        return ["arguments must be a JSON object, not {}".format(type(args).__name__)]

    if args == {}:
        errors.append("arguments must not be empty {} — include description, prompt, subagent_type, model")

    if not _is_non_empty_string(args.get("description")):
        errors.append("missing or empty required field: description (short 3–5 word title)")

    errors.extend(_validate_prompt_value(args.get("prompt"), repo_root=repo_root))

    rib = args.get("run_in_background")
    if rib is not None and not isinstance(rib, bool):
        errors.append(
            f"run_in_background must be boolean true/false, got {type(rib).__name__}"
        )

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


def validate_payload(
    payload: Any, *, allow_bare: bool = False, repo_root: Path | None = None
) -> list[str]:
    if not isinstance(payload, dict):
        return [f"top-level JSON must be an object, got {type(payload).__name__}"]
    try:
        args, envelope_errors = _extract_task_arguments(payload, allow_bare=allow_bare)
    except ValueError as exc:
        return [str(exc)]
    if envelope_errors:
        return envelope_errors
    return validate_task_arguments(args, repo_root=repo_root)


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
    parser.add_argument(
        "--allow-bare",
        action="store_true",
        help="Accept bare Task arguments without CallDynamicTool envelope (internal legacy only)",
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

    errors = validate_payload(payload, allow_bare=ns.allow_bare)
    if errors:
        print("coordinator-task validate FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        print(
            "\nMandatory shape: CallDynamicTool namespace=cursor, toolName=Task, "
            "arguments={{description, prompt, subagent_type, model, run_in_background?}} — "
            "fix payload and re-run validate; do not retry Task invoke with the same JSON. "
            "See tools/coordinator_task_spawn.py and .cursor/rules/task-spawn-require-prompt.mdc",
            file=sys.stderr,
        )
        return 1

    print("coordinator-task validate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())