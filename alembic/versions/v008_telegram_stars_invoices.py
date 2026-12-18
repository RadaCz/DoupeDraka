"""Telegram Stars invoice audit table for narrator credit purchases."""

from alembic import op
import sqlalchemy as sa

revision = "v008"
down_revision = "v007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "telegram_stars_invoices",
        sa.Column("payload", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("package_key", sa.String(length=32), nullable=False),
        sa.Column("stars_amount", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("telegram_payment_charge_id", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("payload"),
    )
    op.create_index("ix_telegram_stars_invoices_user_id", "telegram_stars_invoices", ["user_id"])
    op.create_index("ix_telegram_stars_invoices_created_at", "telegram_stars_invoices", ["created_at"])
    op.create_index(
        "ix_telegram_stars_invoices_telegram_payment_charge_id",
        "telegram_stars_invoices",
        ["telegram_payment_charge_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_telegram_stars_invoices_telegram_payment_charge_id", table_name="telegram_stars_invoices")
    op.drop_index("ix_telegram_stars_invoices_created_at", table_name="telegram_stars_invoices")
    op.drop_index("ix_telegram_stars_invoices_user_id", table_name="telegram_stars_invoices")
    op.drop_table("telegram_stars_invoices")