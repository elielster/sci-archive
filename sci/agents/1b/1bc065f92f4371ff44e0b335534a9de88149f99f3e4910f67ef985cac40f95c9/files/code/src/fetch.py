"""Download pinned public PGP data into data/raw/ (cached, throttled, no git).

Usage: python3 -I src/fetch.py
Files are only stored, never executed or unpacked.
"""
import hashlib
import json
import os
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
META_SHA = "9f2ae3bc1c45f98ca124ce1e22e2fa5b8f87bf32"
UA = {"User-Agent": "geniza-research-client/0.1"}
_last = {}


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print("cached", dest, os.path.getsize(dest))
        return
    host = url.split("/")[2]
    wait = 1.1 - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        with open(dest + ".part", "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
    _last[host] = time.time()
    os.replace(dest + ".part", dest)
    print("fetched", dest, os.path.getsize(dest))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    files = []
    for name in ("documents", "fragments", "footnotes", "sources"):
        dest = os.path.join(RAW, "pgp-metadata", name + ".csv")
        get(f"https://raw.githubusercontent.com/princetongenizalab/pgp-metadata/{META_SHA}/data/{name}.csv", dest)
        files.append(dest)
    ref = os.path.join(RAW, "pgp-text", "commit.json")
    get("https://api.github.com/repos/princetongenizalab/pgp-text/commits/main", ref)
    with open(ref) as f:
        text_sha = json.load(f)["sha"]
    tar = os.path.join(RAW, "pgp-text", "pgp-text.tar.gz")
    get(f"https://codeload.github.com/princetongenizalab/pgp-text/tar.gz/{text_sha}", tar)
    files.append(tar)
    manifest = {
        "pgp-metadata_commit": META_SHA,
        "pgp-text_commit": text_sha,
        "sha256": {os.path.relpath(p, ROOT): sha256(p) for p in files},
    }
    with open(os.path.join(RAW, "SOURCES.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
