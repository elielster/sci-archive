"""Relation-aware count of the ACCEPTED pairs of a decision file.

python3 -I src/s2_decide_relation_score.py <key.jsonl> <decisions.tsv> <out.json> <pairs.tsv>
KEY_JOIN (candidate record holds another part of the query's join group) is decided from the key first, then
src/pgp_relations.py. The query's own record is ignored. <out.json> holds aggregates only; <pairs.tsv> is private:
q_nli c_nli c_page q_shelf c_shelf class flags dscore
"""
import collections
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from pgp_relations import Relations  # noqa: E402

CLASSES = ['KEY_JOIN', 'JOIN', 'SAME_SHELF', 'MENTIONED', 'CO_MENTIONED', 'ADJACENT', 'UNLINKED', 'NOT_IN_PGP', 'UNRESOLVED']


def read_key(path):
    with open(path, encoding='utf-8') as f:
        key = {r['uid']: r for r in map(json.loads, f)}
    group = collections.defaultdict(set)
    for r in key.values():
        group[r['group']].add(r['nli_id'])
    return key, group


def main():
    keyf, decf, outf, pairf = sys.argv[1:5]
    key, group = read_key(keyf)
    rel = Relations()
    rows = collections.Counter()
    pairs = {c: set() for c in CLASSES}
    flagged_rows, flagged, allpairs, out = 0, set(), set(), []
    with open(decf, encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) < 7 or p[0] not in key or p[6].strip() != '1':
                continue
            q = key[p[0]]
            a, b = q['nli_id'], p[1]
            if a == b:
                continue
            cls, flags = rel.classify(a, b)
            if b in group[q['group']]:
                cls = 'KEY_JOIN'
            pair = frozenset((a, b))
            rows[cls] += 1
            pairs[cls].add(pair)
            allpairs.add(pair)
            if flags and cls not in ('KEY_JOIN', 'JOIN'):
                flagged_rows += 1
                flagged.add(pair)
            out.append((float(p[5]), [a, b, p[2], rel.shelf(a), rel.shelf(b), cls, ','.join(sorted(flags))]))
    res = dict(decisions=os.path.basename(decf), accepted_rows=sum(rows.values()), distinct_record_pairs=len(allpairs),
               classes={c: dict(rows=rows[c], record_pairs=len(pairs[c])) for c in CLASSES},
               partner_adjacent_flag=dict(rows=flagged_rows, record_pairs=len(flagged)))
    with open(outf, 'w') as f:
        json.dump(res, f, indent=1)
    with open(pairf, 'w', encoding='utf-8') as f:
        for d, r in sorted(out, key=lambda x: -x[0]):
            f.write('\t'.join(r + ['%.5f' % d]) + '\n')
    print(json.dumps(res))


if __name__ == '__main__':
    main()
