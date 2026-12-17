"""CI contract: backend-postgres runs the fast pytest layer on PostgreSQL (queue item 10)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_YML = ROOT / ".github" / "workflows" / "ci.yml"


def test_backend_postgres_job_runs_fast_layer_on_postgres():
    text = CI_YML.read_text(encoding="utf-8")
    assert "backend-postgres:" in text
    assert "docker-alembic:" not in text
    postgres_block = text.split("backend-postgres:", 1)[1].split("\n  backend-slow:", 1)[0]
    assert 'PYTEST_DATABASE_URL: postgresql+asyncpg://' in postgres_block
    assert "alembic upgrade head" in postgres_block or "alembic upgrade" in postgres_block
    assert "alembic check" in postgres_block
    assert 'pytest -q -m "not slow"' in postgres_block
    assert "DOUPE_LIVE_HTTP" in postgres_block
    assert "public.ecr.aws/docker/library/postgres:16" in postgres_block
    assert "Build API Docker image" in postgres_block
    assert "doupe-api:ci alembic check" in postgres_block
    assert "doupedraka_runtime_ci" in postgres_block
    assert "Create isolated DB for runtime-image Alembic" in postgres_block
    assert "Billing settlement 37.4 (Postgres)" in postgres_block
    assert "test_sprint37_4_billing_settlement.py" in postgres_block


def test_docker_base_images_default_to_ecr_public_mirror():
    root = ROOT
    for name in ("Dockerfile", "frontend/Dockerfile"):
        text = (root / name).read_text(encoding="utf-8")
        assert "public.ecr.aws/docker/library/" in text