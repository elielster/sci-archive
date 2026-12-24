"""Dilution check for GEN-20261224-08A: do ranks grow in proportion to the number of candidates?

python3 -I src/retr_iso_dilution.py <account.tsv> [factor=9.65]
Reads the per-group table of src/retr_iso_account.py. Model: decoys ahead of the true partner at full scale
= factor x decoys ahead among the sampled candidates, i.e. rank_C = 1 + factor * (rank_B - 1). Prints ranks without group ids.
"""
import sys

f = float(sys.argv[2]) if len(sys.argv) > 2 else 9.65
rows = []
for i, l in enumerate(open(sys.argv[1])):
    if i == 0:
        continue
    g, s, a, b, c, path = l.rstrip('\n').split('\t')
    v = lambda x: None if x == 'None' else int(x)
    rows.append((int(s), v(a), v(b), v(c)))
rows.sort(key=lambda r: (r[2] is None, r[2] or 0))
print('suspect rank_A rank_B rank_C predicted_C')
for s, a, b, c in rows:
    pred = None if b is None else round(1 + f * (b - 1))
    print(s, a, b, c, pred)
for label, sel in (('all', rows), ('clean', [r for r in rows if not r[0]])):
    n = len(sel)
    pred10 = sum(1 for s, a, b, c in sel if b is not None and 1 + f * (b - 1) <= 10)
    pred50 = sum(1 for s, a, b, c in sel if b is not None and 1 + f * (b - 1) <= 50)
    obs10 = sum(1 for s, a, b, c in sel if c is not None and c <= 10)
    obs50 = sum(1 for s, a, b, c in sel if c is not None and c <= 50)
    print('%s n=%d top10 predicted %d observed %d; top50 predicted %d observed %d' % (label, n, pred10, obs10, pred50, obs50))
