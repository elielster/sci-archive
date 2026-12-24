"""GEN-20261224-08A: account for every join group across the two steps of the whole-corpus collapse.

python3 -I src/retr_iso_account.py <key.jsonl> <out.tsv> <K> <A.tsv> <B.tsv> <C.tsv> [suspect_groups.tsv]
A = 98k candidates, 98k statistics; B = the same candidates, whole-corpus statistics (df, cap, idf, norms);
C = whole corpus. Step 1 (A -> B) changes scoring only, step 2 (B -> C) adds candidates only.
Group rank = best rank of a true partner page (same group, other record) over the group's query pages (None = not in top 50).
Per-group rows go to <out.tsv> (private: group ids); only aggregate counts are printed.
"""
import sys, json, collections


def ranks(key, tsv):
    groups = collections.defaultdict(list)
    for u, r in key.items():
        groups[r['group']].append(u)
    jg = {g: us for g, us in groups.items() if len({key[u]['nli_id'] for u in us}) >= 2}
    partners = {u: {key[v]['page_id'] for v in us if key[v]['nli_id'] != key[u]['nli_id']} for us in jg.values() for u in us}
    ranked = collections.defaultdict(list)
    for line in open(tsv, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        ranked[p[0]].append(int(p[4]))
    out = {}
    for g, us in jg.items():
        best = None
        for u in us:
            r = next((i + 1 for i, p in enumerate(ranked.get(u, [])) if p in partners[u]), None)
            if r and (best is None or r < best):
                best = r
        out[g] = best
    return out


def main():
    keyf, outf, K = sys.argv[1], sys.argv[2], int(sys.argv[3])
    key = {}
    for l in open(keyf, encoding='utf-8'):
        r = json.loads(l)
        key[r['uid']] = r
    A, B, C = (ranks(key, f) for f in sys.argv[4:7])
    suspect = set()
    if len(sys.argv) > 7:
        suspect = set(l.split()[0] for l in open(sys.argv[7]) if l.strip())
    hit = lambda r: r is not None and r <= K
    cls = collections.Counter()
    cls_clean = collections.Counter()
    with open(outf, 'w') as f:
        f.write('group\tsuspect\trank_A\trank_B\trank_C\tpath\n')
        for g in sorted(A):
            path = ''.join('1' if hit(x[g]) else '0' for x in (A, B, C))
            f.write('%s\t%d\t%s\t%s\t%s\t%s\n' % (g, g in suspect, A[g], B[g], C[g], path))
            cls[path] += 1
            if g not in suspect:
                cls_clean[path] += 1
    names = {'111': 'kept through both steps', '110': 'lost when candidates were added (step 2)',
             '100': 'lost when statistics changed (step 1), stays lost', '101': 'lost at step 1, regained at step 2',
             '000': 'never in the top K', '010': 'gained at step 1, lost at step 2', '011': 'gained at step 1, kept',
             '001': 'gained at step 2 only'}
    for label, c in (('all groups', cls), ('without suspect groups', cls_clean)):
        n = sum(c.values())
        print('%s: n=%d  top-%d hits A=%d B=%d C=%d' % (label, n, K, sum(v for p, v in c.items() if p[0] == '1'),
              sum(v for p, v in c.items() if p[1] == '1'), sum(v for p, v in c.items() if p[2] == '1')))
        for p in sorted(c, reverse=True):
            print('   %s  %-55s %d' % (p, names[p], c[p]))


if __name__ == '__main__':
    main()
