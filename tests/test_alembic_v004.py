"""Alembic chain for narrator tier default (E2)."""

import os
import subprocess
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory

ROOT = Path(__file__).resolve().parents[1]


def _run_alembic(database_url: str, *args: str) -> None:
    env = {**os.environ, "DATABASE_URL": database_url}
    result = subprocess.run(
        ["alembic", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise AssertionError(
            f"alembic {' '.join(args)} failed:\n{result.stdout}\n{result.stderr}"
        )


def test_v004_follows_v003_in_revision_chain():
    config = Config("alembic.ini")
    script = ScriptDirectory.from_config(config)
    v004 = script.get_revision("v004")
    assert v004 is not None
    assert v004.down_revision == "v003"
    v005 = script.get_revision("v005")
    assert v005 is not None
    assert v005.down_revision == "v004"
    v006 = script.get_revision("v006")
    assert v006 is not None
    assert v006.down_revision == "v005"
    v007 = script.get_revision("v007")
    assert v007 is not None
    assert v007.down_revision == "v006"
    v008 = script.get_revision("v008")
    assert v008 is not None
    assert v008.down_revision == "v007"
    heads = script.get_heads()
    assert heads == ["v008"]


def test_v007_ledger_ref_unique_index_in_model_metadata() -> None:
    from app.db import EnergyTransaction

    indexes = {idx.name: idx for idx in EnergyTransaction.__table__.indexes}
    ledger_idx = indexes.get("ix_energy_transactions_ledger_ref")
    assert ledger_idx is not None
    assert ledger_idx.unique is True
    assert "ledger_ref" in {c.name for c in ledger_idx.columns}


def test_v008_stars_charge_id_unique_index_in_model_metadata() -> None:
    from app.db import TelegramStarsInvoice

    indexes = {idx.name: idx for idx in TelegramStarsInvoice.__table__.indexes}
    charge_idx = indexes.get("ix_telegram_stars_invoices_telegram_payment_charge_id")
    assert charge_idx is not None
    assert charge_idx.unique is True
    assert "telegram_payment_charge_id" in {c.name for c in charge_idx.columns}


def test_sqlite_create_all_stamped_head_passes_alembic_check(tmp_path: Path) -> None:
    """SQLite dev bootstrap uses create_all; stamped head must match models."""
    import asyncio

    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool

    from app.db import Base

    db_file = tmp_path / "alembic_check.db"
    url = f"sqlite+aiosqlite:///{db_file.as_posix()}"

    async def _create_all() -> None:
        engine = create_async_engine(
            url,
            connect_args={"timeout": 30},
            poolclass=NullPool,
        )
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(_create_all())
    _run_alembic(url, "stamp", "head")
    _run_alembic(url, "check")
