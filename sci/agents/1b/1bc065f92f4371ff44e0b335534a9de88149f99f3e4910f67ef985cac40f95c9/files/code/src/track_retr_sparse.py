"""Director's sparse RETRIEVER (not a decider): top-K candidate pages per page by tf-idf cosine over an inverted index.

python3 -I src/track_retr_sparse.py <pile.jsonl> <out.tsv> [mode=w|wb|c4|wc4] [maxdf_frac=0.05] [topk=50]

mode: w = words (>= 2 Hebrew letters, final forms folded); wb = words + word bigrams; c4 = character 4-grams inside
words padded with '_' ; wc4 = words + character 4-grams. Features on more than maxdf_frac of the pages (at least 5) are
dropped; weight = log(N/df); page vectors are L2-normalised over kept features (binary tf). No accept decisions: the
accept column is 0. Cost: sum over features of df^2 (bounded by the df cap), no all-pairs step; memory = postings.
"""
import sys, json, math, collections, time, resource, heapq

pile, out = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'w'
FRAC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
TOPK = int(sys.argv[5]) if len(sys.argv) > 5 else 50
t0 = time.time()
FOLD = str.maketrans('ךםןףץ', 'כמנפצ')


def feats(text):
    ws = [''.join(ch for ch in w.translate(FOLD) if 'א' <= ch <= 'ת') for w in text.split()]
    ws = [w for w in ws if len(w) >= 2]
    bag = set()
    if MODE in ('w', 'wb', 'wc4'):
        bag.update(ws)
    if MODE == 'wb':
        bag.update(a + ' ' + b for a, b in zip(ws, ws[1:]))
    if MODE in ('c4', 'wc4'):
        for w in ws:
            p = '_' + w + '_'
            bag.update('#' + p[i:i + 4] for i in range(len(p) - 3))
    return bag


uids, docs = [], []
with open(pile, encoding='utf-8') as f:
    for l in f:
        d = json.loads(l)
        uids.append(d['uid'])
        docs.append(feats(d['text']))
N = len(docs)
df = collections.Counter(w for b in docs for w in b)
cap = max(5, int(FRAC * N))
idf = {w: math.log(N / n) for w, n in df.items() if 2 <= n <= cap}
post = collections.defaultdict(list)
vec = []
for i, b in enumerate(docs):
    kept = [w for w in b if w in idf]
    nrm = math.sqrt(sum(idf[w] ** 2 for w in kept)) or 1.0
    vec.append((kept, nrm))
    for w in kept:
        post[w].append(i)
del docs
n_rows = 0
with open(out, 'w') as g:
    for i, (kept, nrm) in enumerate(vec):
        acc = collections.defaultdict(float)
        for w in kept:
            x = idf[w] ** 2
            for j in post[w]:
                if j != i:
                    acc[j] += x
        for j, v in heapq.nlargest(TOPK, acc.items(), key=lambda kv: kv[1] / vec[kv[0]][1]):
            g.write('%s\t%s\t%.5f\t0\n' % (uids[i], uids[j], v / (nrm * vec[j][1])))
            n_rows += 1
print('pages', N, 'features kept', len(idf), 'rows', n_rows, 'mode', MODE, 'maxdf', cap, 'sec %.2f' % (time.time() - t0),
      'peakMiB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
