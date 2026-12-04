import io, shutil

p = 'app/api.py'
shutil.copyfile(p, p + '.pre-ledger.bak')
s = io.open(p, encoding='utf-8').read()

anchor = 'from .billing_policy import narration_charge_applies\n'
assert s.count(anchor) == 1
add = ('from .billing_settlement import (\n'
       '    BILLING_HELD,\n'
       '    BILLING_NONE,\n'
       '    BILLING_REFUNDED,\n'
       '    BILLING_SETTLED,\n'
       '    debit_ledger_ref,\n'
       '    refund_ledger_ref,\n'
       ')\n')
s = s.replace(anchor, add + anchor)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('imports inserted, len', len(s))
