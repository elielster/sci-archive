"""Development error reading: look.py <out.tsv> <n>: top wrong pairs with shared rare words, and texts' heads."""
import sys, json, sqlite3
sys.path.insert(0, 'tracks/S2b')
from decide import Page, Decider
truth = {}
for l in open('tracks/common/s2_dev/truth.tsv'):
    u, r, p = l.split(); truth[u] = r
Q = {}
for l in open('tracks/common/s2_dev/queries.jsonl'):
    d = json.loads(l); Q[d['uid']] = d['text']
R = [l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
R.sort(key=lambda r: -float(r[5]))
n = int(sys.argv[2]); D = Decider()
db = sqlite3.connect('file:data/midrash.sqlite?mode=ro', uri=True)
print(''.join('+' if truth[r[0]] == r[1] else '-' for r in R[:200]))
for r in [r for r in R[:200] if truth[r[0]] != r[1]][:n]:
    t = db.execute('select text from pages where page_id=?', (int(r[4]),)).fetchone()[0]
    q = Page(Q[r[0]]); p = Page(t)
    sh = sorted(q.set & p.set, key=lambda x: -D.idf(x))
    print('==', r[0], r[1], r[4], r[5], 'len', len(q.w), len(p.w), 'shared', len(sh), ' '.join('%s:%.0f' % (x, D.idf(x)) for x in sh[:12]))
    print('  Q', Q[r[0]][:130].replace('\n', ' | ')); print('  C', t[:130].replace('\n', ' | '))
