"""Rebuild data/corpus.sqlite from the files fetched by src/fetch.py.

Usage: python3 -I src/build_corpus.py
"""
import collections
import csv
import json
import os
import re
import sqlite3
import sys
import tarfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shelfmark import clean, members, parse  # noqa: E402

csv.field_size_limit(sys.maxsize)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
DB = os.path.join(ROOT, "data", "corpus.sqlite")

SCHEMA = """
CREATE TABLE fragments(fragment_id INTEGER PRIMARY KEY, raw_shelfmark TEXT, shelfmark TEXT UNIQUE,
  library TEXT, collection TEXT, pgp_library TEXT, pgp_collection TEXT, iiif_url TEXT, url TEXT,
  multifragment INTEGER, provenance TEXT, provenance_display TEXT, shelfmarks_historic TEXT, pgpids TEXT);
CREATE TABLE documents(pgpid INTEGER PRIMARY KEY, type TEXT, description TEXT, shelfmark TEXT, tags TEXT,
  languages_primary TEXT, languages_secondary TEXT, doc_date_original TEXT, doc_date_calendar TEXT,
  doc_date_standard TEXT, inferred_date TEXT, url TEXT, iiif_urls TEXT, has_image INTEGER,
  has_transcription INTEGER, has_translation INTEGER, has_transcription_text INTEGER,
  side TEXT, region TEXT, multifragment TEXT);
CREATE TABLE doc_fragments(pgpid INTEGER, shelfmark TEXT, position INTEGER, raw_shelfmark TEXT,
  fragment_id INTEGER, PRIMARY KEY(pgpid, shelfmark));
CREATE TABLE transcriptions(pgpid INTEGER, filename TEXT, text TEXT);
CREATE VIRTUAL TABLE docs_fts USING fts5(pgpid UNINDEXED, description, transcription,
  tokenize='unicode61 remove_diacritics 2');
CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
"""


def rows(name):
    with open(os.path.join(RAW, "pgp-metadata", name + ".csv"), encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def read_transcriptions():
    """Stream the pgp-text tarball; member layout BUCKET/PGPID/PGPIDn_sS_author_transcription.txt."""
    pat = re.compile(r"^[^/]+/\d+/(\d+)/(PGPID\d+_[^/]*_transcription\.txt)$")
    out = []
    with tarfile.open(os.path.join(RAW, "pgp-text", "pgp-text.tar.gz"), "r|gz") as tf:
        for m in tf:
            hit = pat.match(m.name)
            if hit and m.isfile():
                text = tf.extractfile(m).read().decode("utf-8", "replace").strip()
                if text:
                    out.append((int(hit[1]), hit[2], text))
    return sorted(out)


def main():
    t0 = time.time()
    timing = {}
    if os.path.exists(DB + ".tmp"):
        os.remove(DB + ".tmp")
    db = sqlite3.connect(DB + ".tmp")
    db.executescript(SCHEMA)

    frag_ids = {}
    dup = 0
    for r in rows("fragments"):
        p = parse(r["shelfmark"])
        # PGP shelfmarks are unique; keep the full cleaned string so sides are never merged here.
        key = clean(r["shelfmark"])
        if key in frag_ids:
            dup += 1
            continue
        cur = db.execute(
            "INSERT INTO fragments VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r["shelfmark"], key, p.library, p.collection, r["library_abbrev"], r["collection_abbrev"],
             r["iiif_url"], r["url"], int(r["is_multifragment"] == "Y"), r["provenance"],
             r["provenance_display"], r["shelfmarks_historic"], r["pgpids"]))
        frag_ids[key] = cur.lastrowid
    timing["fragments"] = time.time() - t0

    t = time.time()
    trans = read_transcriptions()
    db.executemany("INSERT INTO transcriptions VALUES(?,?,?)", trans)
    text = collections.defaultdict(list)
    for pgpid, _, body in trans:
        text[pgpid].append(body)
    timing["transcriptions"] = time.time() - t

    t = time.time()
    unmatched = 0
    for r in rows("documents"):
        pgpid = int(r["pgpid"])
        body = "\n\n".join(text.get(pgpid, []))
        mem = members(r["shelfmark"])
        matched = []
        for pos, p in enumerate(mem, 1):
            fid = frag_ids.get(clean(p.raw), frag_ids.get(p.key))
            unmatched += fid is None
            matched.append(fid)
            db.execute("INSERT INTO doc_fragments VALUES(?,?,?,?,?)", (pgpid, p.key, pos, p.raw, fid))
        has_image = bool(r["iiif_urls"].strip(" ;")) or any(
            fid and db.execute("SELECT iiif_url<>'' FROM fragments WHERE fragment_id=?", (fid,)).fetchone()[0]
            for fid in matched)
        db.execute(
            "INSERT INTO documents VALUES(" + ",".join("?" * 20) + ")",
            (pgpid, r["type"], r["description"], r["shelfmark"], r["tags"], r["languages_primary"],
             r["languages_secondary"], r["doc_date_original"], r["doc_date_calendar"], r["doc_date_standard"],
             r["inferred_date_standard"], r["url"], r["iiif_urls"], int(has_image),
             int(r["has_transcription"] == "Y"), int(r["has_translation"] == "Y"), int(bool(body)),
             r["side"], r["region"], r["multifragment"]))
        db.execute("INSERT INTO docs_fts VALUES(?,?,?)", (pgpid, r["description"], body))
    timing["documents"] = time.time() - t

    db.execute("CREATE INDEX ix_df_shelf ON doc_fragments(shelfmark)")
    with open(os.path.join(RAW, "SOURCES.json")) as f:
        db.execute("INSERT INTO meta VALUES('sources',?)", (f.read(),))
    timing["total"] = time.time() - t0
    stats = {"seconds": {k: round(v, 2) for k, v in timing.items()},
             "duplicate_fragment_shelfmarks_skipped": dup, "doc_members_without_fragment_row": unmatched}
    db.execute("INSERT INTO meta VALUES('build',?)", (json.dumps(stats),))
    db.commit()
    for table in ("fragments", "documents", "doc_fragments", "transcriptions", "docs_fts"):
        print(table, db.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
    print(json.dumps(stats))
    db.close()
    os.replace(DB + ".tmp", DB)


if __name__ == "__main__":
    main()
