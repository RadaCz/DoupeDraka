"""E2E harness phase budgets — config lives in frontend/e2e/e2e-harness-config.mjs (see validate-e2e-harness.mjs)."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HARNESS_CONFIG = REPO / "frontend" / "e2e" / "e2e-harness-config.mjs"
GHOUL_SPEC = REPO / "frontend" / "e2e" / "ghoul-paralysis-combat.spec.ts"
RUNNER = REPO / "frontend" / "e2e" / "run-tests.mjs"

RUNNER_TEARDOWN_BUFFER_MS = 45_000


def _config_src() -> str:
    return HARNESS_CONFIG.read_text(encoding="utf-8")


def _runner_src() -> str:
    return RUNNER.read_text(encoding="utf-8")


def _phase_outer_ms(spec_key: str, phase_args: list[str]) -> int:
    """Mirror phaseTimeoutMs for one dedicated spec phase via Node (single source of truth)."""
    import json
    import subprocess

    args_json = json.dumps(phase_args)
    script = f"""
import {{ phaseTimeoutMs }} from './e2e/e2e-harness-config.mjs';
const phase = {args_json};
console.log(phaseTimeoutMs(phase));
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        cwd=REPO / "frontend",
        capture_output=True,
        text=True,
        check=True,
    )
    return int(proc.stdout.strip())


def test_ghoul_runner_phase_timeout_covers_playwright_budget():
    cfg = _config_src()
    spec_src = GHOUL_SPEC.read_text(encoding="utf-8")
    pw_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    assert re.search(r"\[DEDICATED_SPECS\.ghoul\]:\s*GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS", cfg)
    outer = _phase_outer_ms("ghoul", ["--project=combat-saves", "e2e/ghoul-paralysis-combat.spec.ts"])
    assert outer >= pw_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_chapter_one_complete_runner_phase_has_teardown_buffer():
    spec_src = (REPO / "frontend" / "e2e" / "chapter-one-complete-ui.spec.ts").read_text(encoding="utf-8")
    spec_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    outer = _phase_outer_ms(
        "chapterOneComplete",
        ["--project=chapter-journey", "e2e/chapter-one-complete-ui.spec.ts"],
    )
    assert outer >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_alpha_stage_b_market_runner_phase_covers_playwright_budget():
    spec_src = (REPO / "frontend" / "e2e" / "alpha-chapter-ui-stage-market.spec.ts").read_text(encoding="utf-8")
    spec_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    outer = _phase_outer_ms(
        "alphaChapterUiStageMarket",
        ["--project=e2e-smoke", "e2e/alpha-chapter-ui-stage-market.spec.ts"],
    )
    assert outer >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_chapter_one_spine_runner_phase_covers_playwright_budget():
    spec_src = (REPO / "frontend" / "e2e" / "chapter-one-spine-ui.spec.ts").read_text(encoding="utf-8")
    spec_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    outer = _phase_outer_ms(
        "chapterOneSpine",
        ["--project=e2e-smoke", "e2e/chapter-one-spine-ui.spec.ts", "--retries=0"],
    )
    assert outer >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_alpha_stage_c_finale_runner_phase_covers_playwright_budget():
    spec_src = (REPO / "frontend" / "e2e" / "alpha-chapter-ui-stage-finale.spec.ts").read_text(encoding="utf-8")
    spec_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    outer = _phase_outer_ms(
        "alphaChapterUiStageFinale",
        ["--project=e2e-smoke", "e2e/alpha-chapter-ui-stage-finale.spec.ts"],
    )
    assert outer >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_telegram_webview_resume_runner_phase_covers_playwright_budget():
    """Regression class CI #720 — outer 180s SIGKILL while spec declared 240s."""
    spec_src = (REPO / "frontend" / "e2e" / "telegram-webview-resume.spec.ts").read_text(encoding="utf-8")
    spec_ms = int(re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1).replace("_", ""))
    outer = _phase_outer_ms(
        "telegramWebviewResume",
        ["--project=e2e-smoke", "e2e/telegram-webview-resume.spec.ts"],
    )
    assert outer >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS


def test_runner_waits_for_child_close_before_cleanup_and_never_reaps_by_port():
    src = _runner_src()
    assert "child.once('exit'" in src
    assert "child.once('close'" in src
    assert "processCloseObserved: true" in src
    assert "process.on('SIGINT', onSigint)" in src
    assert "process.on('SIGTERM', onSigterm)" in src
    assert "RUNNER_CLOSE_GRACE_MS = 10_000" in src
    assert "reapReservedE2eListeners" not in src
    assert "if (result.ownedPid) killOwnedTree(result.ownedPid)" not in src

    phase_src = src[src.index("const result = await runPlaywright("):]
    assert phase_src.index("assertPortsFree('after phase')") < phase_src.index("rmDatabaseDir(databaseDirectory)")
    assert "if (!result.processCloseObserved)" in phase_src
