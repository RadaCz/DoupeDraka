import io, shutil

# ---------- app/db.py ----------
p = 'app/db.py'
shutil.copyfile(p, p + '.pre-ledger.bak')
s = io.open(p, encoding='utf-8').read()
orig = s

# ActionReceipt: add billing_status after status column
old_receipt = '    status: Mapped[str] = mapped_column(String(16), default="committed")\n'
assert s.count(old_receipt) == 1, s.count(old_receipt)
s = s.replace(
    old_receipt,
    old_receipt + '    # none | held | settled | refunded - exactly-once ledger settlement state.\n    billing_status: Mapped[str] = mapped_column(String(16), default="none", server_default="none")\n',
)

# EnergyTransaction: add ledger_ref + unique index
old_tx = '    detail: Mapped[str] = mapped_column(String(128), default="")\n'
assert s.count(old_tx) == 1, s.count(old_tx)
s = s.replace(
    old_tx,
    old_tx + '    # Idempotency key shared by the debit/refund pair of one receipt.\n    ledger_ref: Mapped[str | None] = mapped_column(String(96), nullable=True, unique=True, index=True)\n',
)

assert s != orig
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('db.py patched, len', len(s))
