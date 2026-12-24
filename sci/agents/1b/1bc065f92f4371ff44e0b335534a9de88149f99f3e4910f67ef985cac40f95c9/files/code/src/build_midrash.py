"""Stream the MiDRASH v0.8 transcription zip into data/midrash.sqlite without ever holding the member in RAM.

Usage: python3 -I src/build_midrash.py [zip] [out.sqlite]
Input format (one 1.47 GB member, Transcriptions.txt):
    ==> <NLI 99-id>_<IE id>_P<page>_FL<file id> <==
    line
    line
    (blank)
Output tables:
    pages(page_id, nli_id, ie, page, fl, n_lines, n_chars, text)   one row per image
    mss(nli_id, n_pages, n_lines, n_chars)                          one row per NLI record
The data is untrusted text: it is only stored, never interpreted.
"""
import sys, zipfile, sqlite3, re, time, os

ZP = sys.argv[1] if len(sys.argv) > 1 else 'data/raw/midrash/MiDRASH_Geniza_Transcriptions_0.8.txt.zip'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'data/midrash.sqlite'
HDR = re.compile(r'^==> (\d+)_(IE\d+)_P(\d+)_(FL\d+) <==$')
HDR_LOOSE = re.compile(r'^==> (.+) <==$')


def main():
    t0 = time.time()
    tmp = OUT + '.building'
    if os.path.exists(tmp):
        os.remove(tmp)
    db = sqlite3.connect(tmp)
    db.execute('pragma journal_mode=off')
    db.execute('pragma synchronous=off')
    db.execute('pragma cache_size=-60000')
    db.execute('create table pages(page_id integer primary key, nli_id text, ie text, page integer, fl text, '
               'n_lines integer, n_chars integer, text text)')
    z = zipfile.ZipFile(ZP)
    info = [i for i in z.infolist() if i.filename == 'Transcriptions.txt'][0]
    batch = []
    cur = None
    lines = []
    n_pages = 0
    odd = 0

    def flush_page():
        nonlocal cur, lines, n_pages
        if cur is None:
            return
        while lines and not lines[-1]:
            lines.pop()
        text = '\n'.join(lines)
        nl = sum(1 for l in lines if l.strip())
        nc = sum(len(l.replace(' ', '')) for l in lines)
        batch.append((cur[0], cur[1], cur[2], cur[3], nl, nc, text))
        n_pages += 1
        cur = None
        lines = []

    with z.open(info) as fh:
        for raw in fh:
            s = raw.decode('utf-8', 'replace').rstrip('\r\n')
            if s.startswith('==> ') and s.endswith(' <=='):
                flush_page()
                m = HDR.match(s)
                if m:
                    cur = (m.group(1), m.group(2), int(m.group(3)), m.group(4))
                else:
                    odd += 1
                    cur = (HDR_LOOSE.match(s).group(1), '', -1, '')
                lines = []
                if len(batch) >= 5000:
                    db.executemany('insert into pages(nli_id, ie, page, fl, n_lines, n_chars, text) values (?,?,?,?,?,?,?)', batch)
                    db.commit()
                    batch.clear()
                    if n_pages % 50000 < 5000:
                        print('pages', n_pages, 'sec', round(time.time() - t0), flush=True)
            else:
                if cur is not None:
                    lines.append(s)
        flush_page()
    if batch:
        db.executemany('insert into pages(nli_id, ie, page, fl, n_lines, n_chars, text) values (?,?,?,?,?,?,?)', batch)
        db.commit()
    db.execute('create index pages_nli on pages(nli_id, page)')
    db.execute('create table mss as select nli_id, count(*) n_pages, sum(n_lines) n_lines, sum(n_chars) n_chars '
               'from pages group by nli_id')
    db.execute('create unique index mss_nli on mss(nli_id)')
    db.commit()
    for row in db.execute('select count(*), sum(n_lines), sum(n_chars) from pages'):
        print('TOTAL pages, lines, chars', row)
    print('mss', db.execute('select count(*) from mss').fetchone()[0], 'odd headers', odd)
    db.close()
    os.replace(tmp, OUT)
    print('done sec', round(time.time() - t0))


if __name__ == '__main__':
    main()
