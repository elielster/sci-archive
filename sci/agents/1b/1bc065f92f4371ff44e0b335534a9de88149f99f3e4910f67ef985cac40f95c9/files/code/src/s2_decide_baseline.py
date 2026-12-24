"""Baseline deciders over a retriever candidate list (the incumbent decision rules; no new evidence).

python3 -I src/s2_decide_baseline.py <candidates.tsv> <out.tsv> <rule> <threshold> [own_page_truth.tsv]
rule = raw    : dscore = retrieval score of the candidate; accept when dscore >= threshold
rule = ratio  : only the best candidate of a query gets dscore = score1 / score2 (others 0); accept when >= threshold
rule = z      : only the best candidate: (score1 - mean(rest)) / std(rest); accept when >= threshold
Rows of the query's own page (page_id listed in the optional truth file, columns uid rec page_id) are dropped first.
"""
import sys, collections, math

cf, of, rule, thr = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
own = {}
if len(sys.argv) > 5:
    for l in open(sys.argv[5]):
        u, rec, pid = l.split()
        own[u] = pid
cands = collections.OrderedDict()
for l in open(cf, encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    if own.get(p[0]) == p[4]:
        continue
    cands.setdefault(p[0], []).append(p)
with open(of, 'w', encoding='utf-8') as f:
    for u, rows in cands.items():
        rows.sort(key=lambda p: -float(p[3]))
        sc = [float(p[3]) for p in rows]
        for i, p in enumerate(rows):
            if rule == 'raw':
                d = sc[i]
            elif i > 0 or len(sc) < 3:
                d = 0.0
            elif rule == 'ratio':
                d = sc[0] / max(sc[1], 1e-9)
            else:
                rest = sc[1:]
                m = sum(rest) / len(rest)
                sd = math.sqrt(sum((x - m) ** 2 for x in rest) / len(rest)) or 1e-9
                d = (sc[0] - m) / sd
            f.write('\t'.join(p[:5] + ['%.5f' % d, '1' if d >= thr and d > 0 else '0']) + '\n')
