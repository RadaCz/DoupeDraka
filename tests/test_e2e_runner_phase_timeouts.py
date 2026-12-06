"""E2E harness: outer runner phase budget must exceed Playwright per-spec timeouts."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUN_TESTS = REPO / "frontend" / "e2e" / "run-tests.mjs"
GHOUL_SPEC = REPO / "frontend" / "e2e" / "ghoul-paralysis-combat.spec.ts"

RUNNER_TEARDOWN_BUFFER_MS = 45_000


def test_ghoul_runner_phase_timeout_covers_playwright_budget():
    run_src = RUN_TESTS.read_text(encoding="utf-8")
    spec_src = GHOUL_SPEC.read_text(encoding="utf-8")
    pw_raw = re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1)
    playwright_ms = int(pw_raw.replace("_", ""))
    sum_match = re.search(
        r"\[DEDICATED_SPECS\.ghoul\]:\s*GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS\s*\+\s*RUNNER_PHASE_TEARDOWN_BUFFER_MS",
        run_src,
    )
    assert sum_match, "ghoul phase must be GHOUL_PLAYWRIGHT_TEST_TIMEOUT_MS + RUNNER_PHASE_TEARDOWN_BUFFER_MS"
    buf_raw = re.search(r"RUNNER_PHASE_TEARDOWN_BUFFER_MS\s*=\s*([\d_]+)", run_src).group(1)
    buffer_ms = int(buf_raw.replace("_", ""))
    phase_ms = playwright_ms + buffer_ms
    assert phase_ms >= playwright_ms + RUNNER_TEARDOWN_BUFFER_MS, (
        f"run-tests ghoul phase {phase_ms}ms must be >= Playwright {playwright_ms}ms + "
        f"{RUNNER_TEARDOWN_BUFFER_MS}ms buffer (trace/teardown)"
    )


def test_chapter_one_complete_runner_phase_has_teardown_buffer():
    run_src = RUN_TESTS.read_text(encoding="utf-8")
    spec_src = (REPO / "frontend" / "e2e" / "chapter-one-complete-ui.spec.ts").read_text(encoding="utf-8")
    assert re.search(
        r"\[DEDICATED_SPECS\.chapterOneComplete\]:\s*"
        r"CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS\s*\+\s*RUNNER_PHASE_TEARDOWN_BUFFER_MS",
        run_src,
    ), "chapter-one-complete phase must outlive Playwright timeout for dumps/traces"
    assert "--retries=0" in run_src and "chapterOneComplete" in run_src
    pw_raw = re.search(r"CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS\s*=\s*([\d_]+)", run_src).group(1)
    buf_raw = re.search(r"RUNNER_PHASE_TEARDOWN_BUFFER_MS\s*=\s*([\d_]+)", run_src).group(1)
    spec_raw = re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1)
    playwright_ms = int(pw_raw.replace("_", ""))
    buffer_ms = int(buf_raw.replace("_", ""))
    spec_ms = int(spec_raw.replace("_", ""))
    assert buffer_ms >= RUNNER_TEARDOWN_BUFFER_MS
    assert playwright_ms == spec_ms == 300_000


def test_alpha_stage_b_market_runner_phase_covers_playwright_budget():
    run_src = RUN_TESTS.read_text(encoding="utf-8")
    spec_src = (REPO / "frontend" / "e2e" / "alpha-chapter-ui-stage-market.spec.ts").read_text(
        encoding="utf-8"
    )
    assert "alphaChapterUiStageMarket" in run_src
    phase_raw = re.search(
        r"\[DEDICATED_SPECS\.alphaChapterUiStageMarket\]:\s*([\d_]+)",
        run_src,
    ).group(1)
    spec_raw = re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1)
    phase_ms = int(phase_raw.replace("_", ""))
    spec_ms = int(spec_raw.replace("_", ""))
    assert phase_ms >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS, (
        f"Stage B runner phase {phase_ms}ms must cover Playwright {spec_ms}ms + "
        f"{RUNNER_TEARDOWN_BUFFER_MS}ms teardown buffer"
    )


def test_chapter_one_spine_runner_phase_covers_playwright_budget():
    run_src = RUN_TESTS.read_text(encoding="utf-8")
    spec_src = (REPO / "frontend" / "e2e" / "chapter-one-spine-ui.spec.ts").read_text(encoding="utf-8")
    assert "chapterOneSpine" in run_src
    phase_raw = re.search(
        r"\[DEDICATED_SPECS\.chapterOneSpine\]:\s*([\d_]+)\s*\+\s*RUNNER_PHASE_TEARDOWN_BUFFER_MS",
        run_src,
    ).group(1)
    spec_raw = re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1)
    buf_raw = re.search(r"RUNNER_PHASE_TEARDOWN_BUFFER_MS\s*=\s*([\d_]+)", run_src).group(1)
    phase_ms = int(phase_raw.replace("_", "")) + int(buf_raw.replace("_", ""))
    spec_ms = int(spec_raw.replace("_", ""))
    assert phase_ms >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS, (
        f"Ch1 spine runner phase {phase_ms}ms must cover Playwright {spec_ms}ms + "
        f"{RUNNER_TEARDOWN_BUFFER_MS}ms teardown buffer"
    )


def test_alpha_stage_c_finale_runner_phase_covers_playwright_budget():
    run_src = RUN_TESTS.read_text(encoding="utf-8")
    spec_src = (REPO / "frontend" / "e2e" / "alpha-chapter-ui-stage-finale.spec.ts").read_text(
        encoding="utf-8"
    )
    assert "alphaChapterUiStageFinale" in run_src
    assert re.search(
        r"\[DEDICATED_SPECS\.alphaChapterUiStageFinale\]:\s*"
        r"CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS\s*\+\s*RUNNER_PHASE_TEARDOWN_BUFFER_MS",
        run_src,
    ), "Stage C finale phase must outlive Playwright timeout for dumps/traces"
    pw_raw = re.search(r"CHAPTER_ONE_COMPLETE_PLAYWRIGHT_MS\s*=\s*([\d_]+)", run_src).group(1)
    buf_raw = re.search(r"RUNNER_PHASE_TEARDOWN_BUFFER_MS\s*=\s*([\d_]+)", run_src).group(1)
    spec_raw = re.search(r"test\.setTimeout\(([\d_]+)", spec_src).group(1)
    phase_ms = int(pw_raw.replace("_", "")) + int(buf_raw.replace("_", ""))
    spec_ms = int(spec_raw.replace("_", ""))
    assert phase_ms >= spec_ms + RUNNER_TEARDOWN_BUFFER_MS
    assert spec_ms == 300_000
