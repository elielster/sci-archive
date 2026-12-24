"""Score a DECISION file (stage 2) against the private join key; aggregates to <out.json>, unlabelled accepted pairs to <leads.tsv>.

python3 -I src/s2_decide_private_score.py <key.jsonl> <decisions.tsv> <out.json> <leads.tsv>
decisions.tsv: uid  nli_id  page  retr_score  page_id  dscore  accept
A candidate is TRUE when its catalogue record (nli_id) holds another part of the query's join group (record level: any page
of the partner record counts). SAME = the query's own record (ignored). Everything else is UNLABELLED: presumed false in
the precision figures, but it may be an uncatalogued join, so those rows are written to the leads file for reading.
Ranking figures: pairs sorted by dscore, largest number of true pairs / joins at precision >= 0.99 / 0.95 / 0.90 / 0.50.
"""
import sys, json, collections


def main():
    keyf, decf, outf, leadf = sys.argv[1:5]
    key = {}
    with open(keyf, encoding='utf-8') as f:
        for l in f:
            r = json.loads(l)
            key[r['uid']] = r
    gnli = collections.defaultdict(set)
    for r in key.values():
        gnli[r['group']].add(r['nli_id'])
    partner_recs = {u: gnli[r['group']] - {r['nli_id']} for u, r in key.items()}
    has_partner = {u for u, s in partner_recs.items() if s}
    rows = []
    with open(decf, encoding='utf-8') as f:
        for l in f:
            p = l.rstrip('\n').split('\t')
            if len(p) < 7 or p[0] not in key:
                continue
            u, nli = p[0], p[1]
            if nli == key[u]['nli_id']:
                continue
            rows.append((float(p[5]), u, nli in partner_recs[u], p[6].strip() == '1', nli, p[2], p[4]))
    acc = [r for r in rows if r[3]]
    true_acc = [r for r in acc if r[2]]
    res = dict(queries=len(key), queries_with_partner=len(has_partner),
               join_groups=len({key[u]['group'] for u in has_partner}),
               pairs_seen=len(rows), true_pairs_seen=sum(1 for r in rows if r[2]),
               joins_with_true_candidate=len({key[r[1]]['group'] for r in rows if r[2]}),
               accepted=len(acc), accepted_true=len(true_acc),
               precision=round(len(true_acc) / max(1, len(acc)), 4),
               joins_asserted_correctly=len({key[r[1]]['group'] for r in true_acc}),
               queries_with_accept=len({r[1] for r in acc}),
               partnerless_queries_with_accept=len({r[1] for r in acc if r[1] not in has_partner}),
               partner_queries_with_only_wrong_accept=len({r[1] for r in acc if r[1] in has_partner} - {r[1] for r in true_acc}))
    rows.sort(key=lambda r: -r[0])
    best = {0.99: (0, 0, 0), 0.95: (0, 0, 0), 0.9: (0, 0, 0), 0.5: (0, 0, 0)}
    tp = 0
    js = set()
    i = 0
    first_false = None
    while i < len(rows):
        j = i
        while j < len(rows) and rows[j][0] == rows[i][0]:
            if rows[j][2]:
                tp += 1
                js.add(key[rows[j][1]]['group'])
            elif first_false is None:
                first_false = (tp, len(js))
            j += 1
        for t in best:
            if tp / j >= t and tp > best[t][0]:
                best[t] = (tp, len(js), j)
        i = j
    for t in best:
        res['ranking_p%d' % round(t * 100)] = dict(true_pairs=best[t][0], joins=best[t][1], pairs_listed=best[t][2])
    res['true_pairs_before_first_unlabelled'] = first_false[0] if first_false else tp
    with open(outf, 'w') as f:
        json.dump(res, f, indent=1)
    with open(leadf, 'w', encoding='utf-8') as f:
        for r in sorted(acc, key=lambda r: -r[0]):
            if not r[2]:
                f.write('\t'.join([r[1], key[r[1]]['nli_id'], str(key[r[1]]['page']), r[4], r[5], r[6], '%.5f' % r[0],
                                   'partner_query' if r[1] in has_partner else 'no_known_partner']) + '\n')
    print(json.dumps(res))


if __name__ == '__main__':
    main()
