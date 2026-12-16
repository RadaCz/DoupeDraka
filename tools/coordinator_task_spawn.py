#!/usr/bin/env python3
"""Build and materialize CallDynamicTool → cursor.Task spawn payloads.

Parents validate with tools/validate_coordinator_task.py before invoke.
File-backed prompts: set prompt to exactly ``$file:/absolute/or/relative/path``;
CallDynamicTool replaces that string with file contents at invoke time.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO / "tools") not in sys.path:
    sys.path.insert(0, str(_REPO / "tools"))

import validate_coordinator_task as vct  # noqa: E402

FILE_PROMPT_PREFIX = "$file:"
CURSOR_NAMESPACE = vct.CURSOR_NAMESPACE
TASK_TOOL = vct.TASK_TOOL


def is_file_prompt_ref(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(FILE_PROMPT_PREFIX)


def file_prompt_path(value: str) -> Path:
    """Path after ``$file:`` prefix (may be relative to repo root)."""
    raw = value[len(FILE_PROMPT_PREFIX) :].strip()
    if not raw:
        raise ValueError("empty path after $file:")
    path = Path(raw)
    if not path.is_absolute():
        path = (_REPO / path).resolve()
    return path


def read_file_prompt(value: str) -> str:
    path = file_prompt_path(value)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"cannot read prompt file {path}: {exc}") from exc
    if not text.strip():
        raise ValueError(f"prompt file is empty: {path}")
    return text


def build_task_arguments(
    description: str,
    prompt: str,
    subagent_type: str,
    model: str,
    *,
    run_in_background: bool = False,
    resume: str | None = None,
    **extra: Any,
) -> dict[str, Any]:
    """Bare Task arguments (must be wrapped before CallDynamicTool invoke)."""
    args: dict[str, Any] = {
        "description": description,
        "prompt": prompt,
        "subagent_type": subagent_type,
        "model": model,
        "run_in_background": run_in_background,
    }
    if resume is not None:
        args["resume"] = resume
    for key, val in extra.items():
        if key in vct.TASK_ARGUMENT_FIELD_NAMES and key not in args:
            args[key] = val
    return args


def build_call_dynamic_tool_payload(task_arguments: dict[str, Any]) -> dict[str, Any]:
    return vct.make_call_dynamic_tool_envelope(task_arguments)


def prompt_from_file_ref(repo_file: Path | str) -> str:
    """Return a ``$file:`` reference for CallDynamicTool (absolute path)."""
    path = Path(repo_file).resolve()
    return f"{FILE_PROMPT_PREFIX}{path.as_posix()}"


def materialize_prompt_in_arguments(
    args: dict[str, Any], *, expand_file_refs: bool = False
) -> dict[str, Any]:
    """Copy arguments; optionally inline ``$file:`` prompt contents for local inspection."""
    out = dict(args)
    prompt = out.get("prompt")
    if expand_file_refs and is_file_prompt_ref(prompt):
        out["prompt"] = read_file_prompt(prompt)
    return out


def write_json_payload(path: Path | str, payload: dict[str, Any], *, indent: int = 2) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")


def validate_before_spawn(payload: dict[str, Any], *, allow_bare: bool = False) -> list[str]:
    return vct.validate_payload(payload, allow_bare=allow_bare)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build coordinator Task spawn JSON (validate with validate_coordinator_task.py)"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    build = sub.add_parser("build", help="Write CallDynamicTool envelope JSON to a file")
    build.add_argument("--description", required=True)
    build.add_argument("--subagent-type", required=True)
    build.add_argument("--model", required=True)
    build.add_argument("--prompt", help="Inline prompt text")
    build.add_argument(
        "--prompt-file",
        help="Read prompt from this file (stored as inline string in JSON, not $file:)",
    )
    build.add_argument(
        "--prompt-file-ref",
        help="Store prompt as $file:/path for CallDynamicTool expansion at invoke",
    )
    build.add_argument("--run-in-background", action="store_true")
    build.add_argument("-o", "--output", required=True, help="Output JSON path")
    build.add_argument(
        "--skip-validate",
        action="store_true",
        help="Write without running validate_payload (not recommended)",
    )

    ns = parser.parse_args(argv)

    if ns.cmd == "build":
        if bool(ns.prompt) + bool(ns.prompt_file) + bool(ns.prompt_file_ref) != 1:
            print(
                "coordinator-task spawn build: specify exactly one of "
                "--prompt, --prompt-file, or --prompt-file-ref",
                file=sys.stderr,
            )
            return 1
        if ns.prompt is not None:
            prompt = ns.prompt
        elif ns.prompt_file is not None:
            prompt = Path(ns.prompt_file).read_text(encoding="utf-8")
        else:
            prompt = prompt_from_file_ref(ns.prompt_file_ref)

        args = build_task_arguments(
            ns.description,
            prompt,
            ns.subagent_type,
            ns.model,
            run_in_background=ns.run_in_background,
        )
        envelope = build_call_dynamic_tool_payload(args)
        if not ns.skip_validate:
            errors = validate_before_spawn(envelope)
            if errors:
                print("coordinator-task spawn build FAILED validation:", file=sys.stderr)
                for err in errors:
                    print(f"  - {err}", file=sys.stderr)
                return 1
        write_json_payload(ns.output, envelope)
        print(f"coordinator-task spawn build OK → {ns.output}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())