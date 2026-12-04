from __future__ import annotations

import io
import shutil
import sys

PATH = r"D:\DoupeDraka\app\api.py"
BAK = r"D:\DoupeDraka\app\api.py.pre-ledger-port.bak"

with io.open(PATH, "r", encoding="utf-8", newline="") as fh:
    src = fh.read()

nl = "\r\n" if "\r\n" in src else "\n"
changed = []


def apply(old: str, new: str, label: str) -> None:
    global src
    if new in src:
        print(f"SKIP (already applied): {label}")
        return
    count = src.count(old)
    if count != 1:
        print(f"STOP: anchor {label!r} matched {count} times — nothing written")
        sys.exit(2)
    src = src.replace(old, new, 1)
    changed.append(label)


def L(*lines: str) -> str:
    return nl.join(lines)


# ---- A: atomic_debit_energy signature + idempotence block + ledger_ref write
apply(
    L(
        "async def atomic_debit_energy(session, user_id: int, tier: str, detail: str) -> int:",
    ),
    L(
        "async def atomic_debit_energy(",
        "    session,",
        "    user_id: int,",
        "    tier: str,",
        "    detail: str,",
        "    *,",
        "    ledger_ref: str | None = None,",
        ") -> int:",
    ),
    "A-signature",
)

apply(
    L(
        "        return record.energy_tenths",
        "    result = await session.execute(",
        "        update(User)",
        "        .where(User.id == user_id, User.energy_tenths >= cost)",
    ),
    L(
        "        return record.energy_tenths",
        "    if ledger_ref:",
        "        existing = await session.scalar(",
        "            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == ledger_ref)",
        "        )",
        "        if existing is not None:",
        "            record = await session.get(User, user_id)",
        "            if record is None:",
        "                raise HTTPException(401, \"User not found\")",
        "            return record.energy_tenths",
        "    result = await session.execute(",
        "        update(User)",
        "        .where(User.id == user_id, User.energy_tenths >= cost)",
    ),
    "A-idempotence",
)

apply(
    L(
        "    session.add(EnergyTransaction(",
        "        user_id=user_id, amount_tenths=-cost, reason=\"turn\",",
        "        detail=detail[:128], balance_after=balance,",
        "    ))",
    ),
    L(
        "    session.add(EnergyTransaction(",
        "        user_id=user_id, amount_tenths=-cost, reason=\"turn\",",
        "        detail=detail[:128], balance_after=balance,",
        "        ledger_ref=ledger_ref,",
        "    ))",
    ),
    "A-ledger_ref-write",
)

# ---- B: atomic_refund_energy signature + idempotence block + ledger_ref write
apply(
    "async def atomic_refund_energy(session, user_id: int, tenths: int, detail: str) -> int:",
    L(
        "async def atomic_refund_energy(",
        "    session,",
        "    user_id: int,",
        "    tenths: int,",
        "    detail: str,",
        "    *,",
        "    ledger_ref: str | None = None,",
        ") -> int:",
    ),
    "B-signature",
)

apply(
    L(
        "        return record.energy_tenths",
        "    result = await session.execute(",
        "        update(User)",
        "        .where(User.id == user_id)",
        "        .values(energy_tenths=User.energy_tenths + tenths)",
    ),
    L(
        "        return record.energy_tenths",
        "    if ledger_ref:",
        "        existing = await session.scalar(",
        "            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == ledger_ref)",
        "        )",
        "        if existing is not None:",
        "            record = await session.get(User, user_id)",
        "            if record is None:",
        "                raise HTTPException(401, \"User not found\")",
        "            return record.energy_tenths",
        "    result = await session.execute(",
        "        update(User)",
        "        .where(User.id == user_id)",
        "        .values(energy_tenths=User.energy_tenths + tenths)",
    ),
    "B-idempotence",
)

apply(
    L(
        "    session.add(EnergyTransaction(",
        "        user_id=user_id,",
        "        amount_tenths=tenths,",
        "        reason=\"refund\",",
        "        detail=detail[:128],",
        "        balance_after=balance,",
        "    ))",
    ),
    L(
        "    session.add(EnergyTransaction(",
        "        user_id=user_id,",
        "        amount_tenths=tenths,",
        "        reason=\"refund\",",
        "        detail=detail[:128],",
        "        balance_after=balance,",
        "        ledger_ref=ledger_ref,",
        "    ))",
    ),
    "B-ledger_ref-write",
)

# ---- C: recover_held_receipt_billing, inserted before billing_tier_for_user
RECOVER = L(
    "",
    "",
    "async def recover_held_receipt_billing(receipt_key: str) -> ActionResponse | None:",
    "    \"\"\"Refund a held receipt exactly once after a crash between debit and reconcile.\"\"\"",
    "    if not receipt_key:",
    "        return None",
    "    async with Session() as session:",
    "        receipt = await session.get(ActionReceipt, receipt_key)",
    "        if receipt is None or receipt.billing_status != BILLING_HELD:",
    "            return None",
    "        debit = await session.scalar(",
    "            select(EnergyTransaction).where(EnergyTransaction.ledger_ref == debit_ledger_ref(receipt_key))",
    "        )",
    "        stored = decode_state(receipt.response)",
    "        refund_tenths = -debit.amount_tenths if debit is not None else 0",
    "        if refund_tenths > 0:",
    "            balance = await atomic_refund_energy(",
    "                session,",
    "                receipt.owner_id,",
    "                refund_tenths,",
    "                f\"held-recovery:{receipt_key[:12]}\",",
    "                ledger_ref=refund_ledger_ref(receipt_key),",
    "            )",
    "        else:",
    "            account = await session.get(User, receipt.owner_id)",
    "            if account is None:",
    "                return None",
    "            balance = account.energy_tenths",
    "        stored[\"energy_tenths\"] = balance",
    "        stored[\"energy\"] = economy.to_units(balance)",
    "        receipt.response = encode_state(stored)",
    "        receipt.billing_status = BILLING_REFUNDED",
    "        receipt.status = \"complete\"",
    "        await session.commit()",
    "        return ActionResponse(**stored)",
    "",
    "",
)

apply(
    L("def billing_tier_for_user(stored_tier: str) -> str:"),
    RECOVER + L("def billing_tier_for_user(stored_tier: str) -> str:"),
    "C-recover-function",
)

# ---- D: reconcile_narrator_billing settles / refunds with ledger_ref
apply(
    L(
        "            balance = await atomic_refund_energy(",
        "                session,",
        "                user_id,",
        "                charged_tenths,",
        "                f\"narration:{narration_status}:{action_detail[:96]}\",",
        "            )",
    ),
    L(
        "            balance = await atomic_refund_energy(",
        "                session,",
        "                user_id,",
        "                charged_tenths,",
        "                f\"narration:{narration_status}:{action_detail[:96]}\",",
        "                ledger_ref=refund_ledger_ref(receipt_key) if receipt_key else None,",
        "            )",
    ),
    "D-refund-ledger_ref",
)

apply(
    L(
        "                    stored[\"narration_status\"] = narration_status",
        "                    receipt.response = encode_state(stored)",
        "            await session.commit()",
        "            refunded = charged_tenths",
    ),
    L(
        "                    stored[\"narration_status\"] = narration_status",
        "                    receipt.response = encode_state(stored)",
        "                    receipt.billing_status = BILLING_REFUNDED",
        "            await session.commit()",
        "            refunded = charged_tenths",
        "    elif charged_tenths > 0 and narration_status == \"narrated\" and receipt_key:",
        "        async with Session() as session:",
        "            receipt = await session.get(ActionReceipt, receipt_key)",
        "            if receipt is not None:",
        "                receipt.billing_status = BILLING_SETTLED",
        "                await session.commit()",
    ),
    "D-settled-branch",
)

# ---- E: debit passes its ledger_ref at the call site
apply(
    L("                    balance = await atomic_debit_energy(session, user.id, billing_tier, text)"),
    L(
        "                    balance = await atomic_debit_energy(",
        "                        session,",
        "                        user.id,",
        "                        billing_tier,",
        "                        text,",
        "                        ledger_ref=debit_ledger_ref(key) if key else None,",
        "                    )",
    ),
    "E-debit-call",
)

# ---- F: receipt written as held (or none) at commit
apply(
    L(
        "                    created_at=receipt_created_at,",
        "                    expires_at=receipt_created_at + IDEMPOTENCY_WINDOW,",
        "                ))",
    ),
    L(
        "                    created_at=receipt_created_at,",
        "                    expires_at=receipt_created_at + IDEMPOTENCY_WINDOW,",
        "                    billing_status=BILLING_HELD if charged_tenths > 0 else BILLING_NONE,",
        "                ))",
    ),
    "F-held-status",
)

# ---- G: replay recovers a held receipt before returning it
apply(
    L(
        "        _assert_receipt_matches_request(receipt, user, character_id, action)",
        "        return _decode_action_receipt_response(decode_state(receipt.response))",
    ),
    L(
        "        _assert_receipt_matches_request(receipt, user, character_id, action)",
        "        if receipt.billing_status == BILLING_HELD:",
        "            await session.commit()",
        "            recovered = await recover_held_receipt_billing(key)",
        "            if recovered is not None:",
        "                return recovered",
        "        return _decode_action_receipt_response(decode_state(receipt.response))",
    ),
    "G-replay-recovery",
)

new_src = src
if not changed:
    print("NOTHING TO DO — all patches already present")
    sys.exit(0)

# byte-safety: back up before writing, compile first
shutil.copyfile(PATH, BAK)
compile(new_src, PATH, "exec")  # SyntaxError here writes nothing

with io.open(PATH, "w", encoding="utf-8", newline="") as fh:
    fh.write(new_src)

print("PATCHED:", ", ".join(changed))
print("backup:", BAK)
print("old_bytes:", len(src.encode("utf-8")), "written_chars:", len(new_src))
