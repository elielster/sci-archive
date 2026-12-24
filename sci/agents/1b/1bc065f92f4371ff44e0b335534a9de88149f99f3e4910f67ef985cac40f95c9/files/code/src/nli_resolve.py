"""Resolve NLI record ids to library, shelfmark, notes and canvases.

Public key-less routes only (both on iiif.nli.org.il):
  MARC XML  /IIIFv21/marc/bib/<id>
  manifest  /IIIFv21/DOCID/PNX_MANUSCRIPTS<id>-1/manifest
Usage: python3 -I src/nli_resolve.py id1 id2 ...
       python3 -I src/nli_resolve.py --file ids.txt --max N
"""
import argparse
import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
import shelfmark  # noqa: E402

MARC_DIR = os.path.join(ROOT, 'data/raw/nli_meta')
MAN_DIR = os.path.join(ROOT, 'data/raw/nli_manifests')
DB = os.path.join(ROOT, 'data/nli_meta.sqlite')
BASE = 'https://iiif.nli.org.il/IIIFv21'
UA = 'geniza-research-client/0.1'
_state = {'last': 0.0, 'fails': 0}


def _get(url, path, offline):
    """Return cached bytes, else fetch (throttled; stops after 3 failures in a row)."""
    if os.path.exists(path):
        with open(path, 'rb') as f:
            return f.read()
    if offline:
        raise OSError('not cached')
    if _state['fails'] >= 3:
        raise OSError('stopped after 3 consecutive failures')
    time.sleep(max(0.0, 1.6 - (time.time() - _state['last'])))
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read(5_000_000)
    except Exception:
        _state['fails'] += 1
        raise
    finally:
        _state['last'] = time.time()
    _state['fails'] = 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.part', 'wb') as f:
        f.write(data)
    os.replace(path + '.part', path)
    return data


def parse_marc(data):
    """List of (tag, ind1, [(code, value), ...]) for every datafield."""
    out = []
    for el in ET.fromstring(data.strip()).iter():
        if el.tag.endswith('datafield'):
            subs = [(s.get('code'), (s.text or '').strip()) for s in el]
            out.append((el.get('tag'), el.get('ind1'), subs))
    return out


def _first(subs, code):
    return next((v for c, v in subs if c == code and v), '')


def pick_holding(fields):
    """(library, shelfmark, source field). 942 with ind1=1 is the current owner."""
    f942 = [(i, s) for t, i, s in fields
            if t == '942' and 'Friedberg' not in _first(s, 'a') and _first(s, 'z')]
    f942.sort(key=lambda x: x[0] != '1')
    if f942:
        s = f942[0][1]
        return _first(s, 'a'), _first(s, 'z'), '942'
    owner = next((_first(s, 'a') for t, _, s in fields
                  if t == '710' and 'current owner' in _first(s, 'e')), '')
    call = next((_first(s, 'e') for t, _, s in fields if t == 'AVA' and _first(s, 'e')), '')
    return owner, call, 'AVA' if call else ''


PREFIX = (('british library', 'BL'), ('alliance', 'AIU'), ('national library of israel', 'NLI'),
          ('jewish theological', 'ENA'), ('hungarian academy', 'DK'))


def normalise(library, mark):
    """Canonical key via shelfmark.parse, adding the library prefix PGP uses."""
    if not mark:
        return ''
    low = library.lower()
    if 'alliance' in low:  # "Ms. VII E 70" -> "VII.E.70"
        mark = re.sub(r'^Ms\.\s*', '', mark)
        mark = re.sub(r'^([IVXL]+) (?:([A-F]) )?(\d+)', lambda m: '.'.join(filter(None, m.groups())), mark)
    elif 'national library of israel' in low:  # "Ms. Heb. 577.1.51=4" -> "577.1/51"
        m = re.match(r'^Ms\. Heb\. ([\d.]+)(?:=(\d+))?$', mark)
        if m:
            series = re.match(r'^(577\.\d+)\.(\d+)$', m[1])
            mark = (f'{series[1]}/{series[2]}' if series
                    else f'{m[2]}°{m[1]}' if m[2] else m[1])
    elif 'hungarian academy' in low:
        mark = re.sub(r'^Ms\. Kaufmann GEN\s*', '', mark)
    if not shelfmark.parse(mark).library:
        for needle, prefix in PREFIX:
            if needle in library.lower():
                mark = f'{prefix} {mark}'
                break
    return shelfmark.parse(mark).key


def canvases(manifest):
    out = []
    for seq in manifest.get('sequences', [])[:1]:
        for c in seq.get('canvases', []):
            res = c['images'][0]['resource']
            sid = (res.get('service') or {}).get('@id') or res.get('@id', '').split('/full/')[0]
            out.append((str(c.get('label', '')), sid.rstrip('/').rsplit('/', 1)[-1]))
    return out


def resolve(nli_id, offline=False):
    nli_id = str(nli_id).strip()
    r = dict(nli_id=nli_id, library='', collection='', shelfmark='', shelfmark_norm='',
             title='', date='', notes=[], license='', canvases=[], source_route='', error='')
    if not re.fullmatch(r'99\d{8,20}', nli_id):
        r['error'] = 'not an NLI record id'
        return r
    errors, routes = [], []
    try:
        fields = parse_marc(_get(f'{BASE}/marc/bib/{nli_id}',
                                 f'{MARC_DIR}/{nli_id}.marc.xml', offline))
        r['library'], r['shelfmark'], src = pick_holding(fields)
        r['shelfmark_norm'] = normalise(r['library'], r['shelfmark'])
        if r['shelfmark_norm']:
            r['collection'] = shelfmark.parse(r['shelfmark_norm']).collection
        for tag, _, subs in fields:
            text = ' '.join(v for c, v in subs if c not in ('2', '8', '9') and v)
            if tag == '245':
                r['title'] = text
            elif tag in ('260', '264') and not r['date']:
                r['date'] = _first(subs, 'c')
            elif tag[0] == '5' and text:
                r['notes'].append(f'{tag}: {text}')
        routes.append(f'marc:{src}' if src else 'marc')
    except Exception as e:
        errors.append(f'marc: {type(e).__name__}: {e}')
    try:
        m = json.loads(_get(f'{BASE}/DOCID/PNX_MANUSCRIPTS{nli_id}-1/manifest',
                            f'{MAN_DIR}/{nli_id}.json', offline))
        r['canvases'] = canvases(m)
        r['license'] = json.dumps(m.get('license', ''), ensure_ascii=False)
        r['title'] = r['title'] or str(m.get('label', ''))
        routes.append('manifest')
    except Exception as e:
        errors.append(f'manifest: {type(e).__name__}: {e}')
    r['source_route'] = '+'.join(routes)
    r['error'] = '; '.join(errors)
    return r


COLS = ('nli_id', 'library', 'collection', 'shelfmark', 'shelfmark_norm', 'title', 'date',
        'notes', 'license', 'source_route', 'error')


def save(rows, db=DB):
    con = sqlite3.connect(db)
    con.execute(f'CREATE TABLE IF NOT EXISTS nli_meta ({COLS[0]} TEXT PRIMARY KEY, '
                + ', '.join(f'{c} TEXT' for c in COLS[1:]) + ')')
    con.execute('CREATE TABLE IF NOT EXISTS canvases (nli_id TEXT, idx INTEGER, label TEXT, '
                'fl TEXT, PRIMARY KEY (nli_id, idx))')
    for r in rows:
        old = con.execute('SELECT error FROM nli_meta WHERE nli_id=?', (r['nli_id'],)).fetchone()
        if r['error'] and old and not old[0]:
            continue  # never overwrite a good row with a failed one
        vals = [json.dumps(r[c], ensure_ascii=False) if c == 'notes' else r[c] for c in COLS]
        con.execute(f'INSERT OR REPLACE INTO nli_meta ({",".join(COLS)}) VALUES '
                    f'({",".join("?" * len(COLS))})', vals)
        con.execute('DELETE FROM canvases WHERE nli_id=?', (r['nli_id'],))
        con.executemany('INSERT INTO canvases VALUES (?,?,?,?)',
                        [(r['nli_id'], i, lab, fl) for i, (lab, fl) in enumerate(r['canvases'])])
    con.commit()
    con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--file')
    ap.add_argument('--max', type=int)
    a = ap.parse_args()
    ids = list(a.ids)
    if a.file:
        with open(a.file, encoding='utf-8') as f:
            ids += [x.split()[0] for x in f if x.strip()]
    for nid in list(dict.fromkeys(ids))[:a.max]:
        r = resolve(nid)
        save([r])
        print(nid, r['library'], '|', r['shelfmark'], '|', len(r['canvases']), 'canvases',
              r['error'], flush=True)


if __name__ == '__main__':
    main()
