"""Score a retr_corpus.py ranking against the private key; only aggregate numbers are written.

python3 -I src/retr_corpus_score.py <key.jsonl> <top.tsv> <meta.json> <out.json>
True partner of a query page: a key page of the same group under another nli_id (matched by page_id).
"""
import sys, json, collections

KS = (1, 3, 5, 10, 20, 50)


def score(key, ranked, present):
    """key: uid -> {group, nli_id, page_id}; ranked: uid -> [page_id] best first; present: page_ids in the corpus."""
    groups = collections.defaultdict(list)
    for u, r in key.items():
        groups[r['group']].append(u)
    jg = {g: us for g, us in groups.items() if len({key[u]['nli_id'] for u in us}) >= 2}
    partners = {u: {key[v]['page_id'] for v in us if key[v]['nli_id'] != key[u]['nli_id']}
                for us in jg.values() for u in us}
    rank = {}
    for u, ps in partners.items():
        rank[u] = next((i + 1 for i, p in enumerate(ranked.get(u, [])) if p in ps), None)
    all_p = set().union(*partners.values()) if partners else set()
    res = {'join_groups': len(jg), 'query_pages_with_partner': len(partners), 'partner_pages': len(all_p),
           'partner_pages_in_corpus': len(all_p & present),
           'groups_retrievable': sum(1 for us in jg.values() if any(partners[u] & present for u in us))}
    for k in KS:
        hit = [u for u, r in rank.items() if r and r <= k]
        res['page_recall_at_%d' % k] = round(len(hit) / max(1, len(partners)), 4)
        res['groups_at_%d' % k] = sum(1 for us in jg.values() if any(u in hit for u in us))
    return res


def main():
    keyf, tsv, metaf, out = sys.argv[1:5]
    with open(keyf, encoding='utf-8') as f:
        key = {r['uid']: r for r in map(json.loads, f)}
    ranked = collections.defaultdict(list)
    with open(tsv, encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            ranked[p[0]].append(int(p[4]))
    with open(metaf) as f:
        meta = json.load(f)
    present = set(meta.pop('present_page_ids'))
    res = dict(meta, **score(key, ranked, present))
    with open(out, 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res))


if __name__ == '__main__':
    main()
