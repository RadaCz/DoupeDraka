"""Add receipt billing_status and energy ledger_ref for idempotent settlement."""

from alembic import op
import sqlalchemy as sa

revision = "v006"
down_revision = "v005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "action_receipts",
        sa.Column("billing_status", sa.String(length=16), nullable=False, server_default="none"),
    )
    op.add_column(
        "energy_transactions",
        sa.Column("ledger_ref", sa.String(length=96), nullable=True),
    )
    op.create_index("ix_energy_transactions_ledger_ref", "energy_transactions", ["ledger_ref"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_energy_transactions_ledger_ref", table_name="energy_transactions")
    op.drop_column("energy_transactions", "ledger_ref")
    op.drop_column("action_receipts", "billing_status")
