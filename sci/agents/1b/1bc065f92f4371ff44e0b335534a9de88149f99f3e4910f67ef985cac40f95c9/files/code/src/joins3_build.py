"""Fresh closed-world join pile from the catalogue's own record ids (no shelfmark lookups, no text placement).

python3 -I src/joins3_build.py
PGP join documents (data/known_joins.jsonl) of which at least two members carry an NLI-hosted IIIF manifest: the manifest
URL names the NLI record, so both parts are known records. Kept when at least two DISTINCT records have pages (>= 3 lines)
in data/midrash.sqlite and neither the document nor any of its records is in the old join keys.
Writes tracks/private/joins3/pile.jsonl (uid, n_lines, n_chars, text), tracks/private/joins3_key.jsonl (uid, group, nli_id,
page, page_id, role, pgpid, shelf, library, n_in_pile) and results/joins3_build.json (aggregates only).
At most 4 pages per record (the first four by page number).
"""
import json, re, sqlite3, hashlib, os, collections

old_pg, old_nli = set(), set()
for fn in ('tracks/private/joins_key.jsonl', 'tracks/private/joins_key_verified.jsonl', 'tracks/private/joins2_key.jsonl'):
    if os.path.exists(fn):
        for l in open(fn, encoding='utf-8'):
            r = json.loads(l)
            if r.get('pgpid'):
                old_pg.add(int(r['pgpid']))
            old_nli.add(str(r['nli_id']))
mid = sqlite3.connect('file:data/midrash.sqlite?mode=ro', uri=True)
mid.execute('PRAGMA cache_size = -8000')
os.makedirs('tracks/private/joins3', exist_ok=True)
st = collections.Counter()
libs = collections.Counter()
seen = set()
used_nli = set()
with open('tracks/private/joins3/pile.jsonl', 'w', encoding='utf-8') as pf, \
        open('tracks/private/joins3_key.jsonl', 'w', encoding='utf-8') as kf:
    for l in open('data/known_joins.jsonl', encoding='utf-8'):
        d = json.loads(l)
        mem = []
        for m in d['members']:
            x = re.search(r'(99\d{10,})', m.get('iiif_url') or '') if 'nli.org.il' in (m.get('iiif_url') or '') else None
            if x:
                mem.append((x.group(1), m['shelfmark'], m.get('library') or ''))
        recs = {}
        for nli, sm, lib in mem:
            recs.setdefault(nli, (sm, lib))
        if len(mem) < 2:
            continue
        st['docs_with_2_nli_members'] += 1
        if len(recs) < 2:
            st['dropped_same_record'] += 1
            continue
        if int(d['pgpid']) in old_pg or any(n in old_nli for n in recs) or any(n in used_nli for n in recs):
            st['dropped_in_old_keys_or_reused'] += 1
            continue
        pages = {}
        for nli in recs:
            rows = mid.execute('SELECT page_id, page, n_lines, n_chars, text FROM pages WHERE nli_id = ? AND n_lines >= 3 '
                               'ORDER BY page LIMIT 4', (nli,)).fetchall()
            if rows:
                pages[nli] = rows
        if len(pages) < 2:
            st['dropped_fewer_than_2_records_with_text'] += 1
            continue
        st['documents'] += 1
        n_in = sum(len(v) for v in pages.values())
        for nli, rows in pages.items():
            used_nli.add(nli)
            st['records'] += 1
            libs[recs[nli][1]] += 1
            for pid, page, nl, nc, text in rows:
                uid = hashlib.sha256(('joins3|%d' % pid).encode()).hexdigest()[:8]
                assert uid not in seen
                seen.add(uid)
                st['pages'] += 1
                pf.write(json.dumps(dict(uid=uid, n_lines=nl, n_chars=nc, text=text), ensure_ascii=False) + '\n')
                kf.write(json.dumps(dict(uid=uid, group='pgp%d' % d['pgpid'], nli_id=nli, page=page, page_id=pid, role='seed',
                                         pgpid=d['pgpid'], shelf=recs[nli][0], library=recs[nli][1], n_in_pile=n_in,
                                         n_dropped=0), ensure_ascii=False) + '\n')
res = dict(st, libraries=dict(libs))
with open('results/joins3_build.json', 'w') as f:
    json.dump(res, f, indent=1)
print(json.dumps(res))
