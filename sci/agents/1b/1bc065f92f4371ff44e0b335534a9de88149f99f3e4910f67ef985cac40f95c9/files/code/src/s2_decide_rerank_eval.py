"""Does a decider re-rank the true partner upwards inside a query's candidate list? Aggregates only.

python3 -I src/s2_decide_rerank_eval.py <key.jsonl> <decisions.tsv>
For every query with a true candidate (record-level truth as in src/s2_decide_private_score.py): rank of the best true
candidate among the query's candidates by retrieval score and by dscore. Reports joins (groups) with a true candidate
at rank 1 / <= 3 / <= 10 under each ordering, and the global rank (over all pairs of all queries) of the best true pair by dscore.
"""
import sys, json, collections

key = {}
for l in open(sys.argv[1], encoding='utf-8'):
    r = json.loads(l)
    key[r['uid']] = r
gnli = collections.defaultdict(set)
for r in key.values():
    gnli[r['group']].add(r['nli_id'])
rows = collections.defaultdict(list)
allp = []
for l in open(sys.argv[2], encoding='utf-8'):
    p = l.rstrip('\n').split('\t')
    if len(p) < 7 or p[0] not in key or p[1] == key[p[0]]['nli_id']:
        continue
    true = p[1] in (gnli[key[p[0]]['group']] - {key[p[0]]['nli_id']})
    rows[p[0]].append((float(p[3]), float(p[5]), true))
    allp.append((float(p[5]), true))
best = {}
for u, rs in rows.items():
    if not any(r[2] for r in rs):
        continue
    by_r = sorted(rs, key=lambda r: -r[0])
    by_d = sorted(rs, key=lambda r: -r[1])
    rr = next(i + 1 for i, r in enumerate(by_r) if r[2])
    rd = next(i + 1 for i, r in enumerate(by_d) if r[2])
    g = key[u]['group']
    b = best.get(g, (99, 99))
    best[g] = (min(b[0], rr), min(b[1], rd))
res = {'joins_with_true_candidate': len(best)}
for k in (1, 3, 10):
    res['retr_rank_le_%d' % k] = sum(1 for b in best.values() if b[0] <= k)
    res['dscore_rank_le_%d' % k] = sum(1 for b in best.values() if b[1] <= k)
allp.sort(key=lambda r: -r[0])
tr = [i + 1 for i, r in enumerate(allp) if r[1]]
res['global_dscore_ranks_of_first_true_pairs'] = tr[:5]
res['pairs'] = len(allp)
print(json.dumps(res))
