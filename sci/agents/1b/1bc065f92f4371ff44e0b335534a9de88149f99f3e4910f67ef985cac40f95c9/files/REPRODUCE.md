# Reproduction

## What was checked while packaging, and what is copied from run records

Re-run while packaging (against our existing index and stored candidate lists):

- both query piles rebuilt from the id-only keys with `src/pile_from_ids.py`: byte-identical to the piles used;
- every retrieval score file re-scored from its stored candidate list: identical;
- the ratio and 8-standard-deviation decision files re-derived: identical; relation class counts: identical;
- the frozen retriever on 1 in 10 of the corpus (`--mod 10`): see "Numerical note";
- the two packaged test files passed.

Added in the revision after the first review: the plain retriever was run once on the fresh pile; the neighbour split
and the index baseline (section 4a) were computed from the stored candidate lists and the page table of the index. The
reviewer of the first draft had rebuilt the index and re-run the frozen retriever on the fresh pile from this package
alone and obtained the same counts (6 / 7 / 8 / 12 of 22).

Not re-run while packaging (commands and figures copied from the run records in `results/*_run.json`): index build,
every whole-corpus pass, the plain retriever, the frozen decision model, all downloads.

## 0. Layout

Start in an empty directory. Copy the contents of `files/code/` into `work/` and `files/keys/` into `keys/` beside it.
All commands run from `work/`. Python 3 with numpy and scipy in `work/.venv` (the scripts add
`.venv/lib/python*/site-packages` to the path). The frozen decision model also needs scikit-learn.

    python3 -m venv .venv
    .venv/bin/pip install numpy scipy scikit-learn
    mkdir -p data/raw/midrash results tracks/private

## 1. Data

- MiDRASH Automatic Transcriptions of the Cairo Geniza Fragments, doi:10.5281/zenodo.17734473, CC BY 4.0. Save
  `MiDRASH_Geniza_Transcriptions_0.8.txt.zip` in `data/raw/midrash/`.
- Princeton Geniza Project metadata and text exports, fetched at pinned versions:

      python3 -I src/fetch.py
      python3 -I src/build_corpus.py

## 2. Index and piles

    python3 -I src/build_midrash.py
    python3 -I src/pile_from_ids.py --keys ../keys

Expected: 948,549 pages; old pile 1,212 pages, fresh pile 106 pages. Index build time and memory were not recorded in
a run record that is packaged here.

## 3. Plain retriever (README section 2)

The 1,212-page row uses `--maxdf 60`; the other rows use the default cap of 200.

    python3 -I src/retr_corpus.py --pile-only --maxdf 60 --out tracks/private/retr_corpus_pile_df60.tsv
    python3 -I src/retr_corpus.py --mod 100 --out tracks/private/retr_corpus_mod100.tsv
    python3 -I src/retr_corpus.py --mod 10 --out tracks/private/retr_corpus_mod10.tsv
    python3 -I src/retr_corpus.py --mod 1 --out tracks/private/retr_corpus_full.tsv
    python3 -I src/retr_corpus.py --mod 1 --cand-mod 10 --out tracks/private/retr_iso_fullstats_cand10.tsv

Score each list (26 verified joins; use `joins_key.jsonl` for the 36 catalogued groups):

    python3 -I src/retr_corpus_score.py tracks/private/joins_key_verified.jsonl tracks/private/retr_corpus_full.tsv tracks/private/retr_corpus_full.tsv.meta.json results/retr_corpus_full_verified.json

| candidates | wall time | peak memory (watchdog) | joins at top 1 / 10 / 50 of 26 |
|---|---|---|---|
| 1,212 (cap 60) | 2.4 s | 143 MiB (script's own figure: 222) | 9 / 18 / 20 |
| 13,281 | 31 s | 271 MiB | 6 / 12 / 18 |
| 98,313 | 69 s | 259 MiB | 4 / 8 / 15 |
| 948,549 | 466 s | 310 MiB | 1 / 3 / 5 |

The run with 98k candidates and whole-corpus statistics took 508 s and 306 MiB.

Competition table and dilution law:

    python3 -I src/retr_iso_account.py tracks/private/joins_key.jsonl tracks/private/account.tsv 10 tracks/private/retr_corpus_mod10.tsv tracks/private/retr_iso_fullstats_cand10.tsv tracks/private/retr_corpus_full.tsv
    python3 -I src/retr_iso_dilution.py tracks/private/account.tsv

Expected for 36 groups: top 10 = 19 / 15 / 7; predicted 7 and 12, observed 7 and 12.

## 4. Frozen retriever (README section 3)

`tracks/S2a/retr.py`, sha256 `951eee56b6dd2f9649111ceef9d4311687632f5319f1a4b902b8f51b2027ebca`.

    python3 -I tracks/S2a/retr.py --mod 1 --out tracks/private/retr_s2a_full.tsv
    python3 -I tracks/S2a/retr.py --mod 1 --topk 50 --queries tracks/private/joins3/pile.jsonl --key tracks/private/joins3_key.jsonl --out tracks/private/retr_s2a_joins3.tsv
    python3 -I src/retr_corpus_score.py tracks/private/joins_key_verified.jsonl tracks/private/retr_s2a_full.tsv tracks/private/retr_s2a_full.tsv.meta.json results/retr_s2a_full_verified.json
    python3 -I src/retr_corpus_score.py tracks/private/joins3_key.jsonl tracks/private/retr_s2a_joins3.tsv tracks/private/retr_s2a_joins3.tsv.meta.json results/retr_s2a_joins3.json

| pile | wall time | peak memory | joins at top 1 / 3 / 10 / 50 |
|---|---|---|---|
| old (26) | 750 s | 236 MiB | 4 / 8 / 12 / 15 |
| fresh (22) | 509 s | 163 MiB | 6 / 7 / 8 / 12 |

Plain retriever on the fresh pile (452 s, 308 MiB; joins at top 1 / 3 / 10 / 50: 0 / 0 / 4 / 5 of 22):

    python3 -I src/retr_corpus.py --mod 1 --queries tracks/private/joins3/pile.jsonl --key tracks/private/joins3_key.jsonl --out tracks/private/retr_plain_joins3.tsv
    python3 -I src/retr_corpus_score.py tracks/private/joins3_key.jsonl tracks/private/retr_plain_joins3.tsv tracks/private/retr_plain_joins3.tsv.meta.json results/retr_plain_joins3.json

## 4a. Neighbour split and index baseline (README section 4)

Both scripts read the page table of the index (read-only) and take seconds. The strata script checks that its totals
equal those of `src/retr_corpus_score.py`. The README uses the rows `record_adjacent` and `record_non_adjacent`
(adjacency over all corpus pages of the member records); `adjacent` uses the key pages only and gives 2 instead of 5
neighbour joins on the old pile and the same 10 on the fresh pile.

    python3 -I src/retr_neighbour_strata.py tracks/private/joins3_key.jsonl tracks/private/retr_s2a_joins3.tsv results/nbr_s2a_joins3.json
    python3 -I src/retr_neighbour_strata.py tracks/private/joins_key_verified.jsonl tracks/private/retr_s2a_full.tsv results/nbr_s2a_full_verified.json
    python3 -I src/retr_neighbour_strata.py tracks/private/joins_key_verified.jsonl tracks/private/retr_corpus_full.tsv results/nbr_plain_full_verified.json
    python3 -I src/retr_neighbour_strata.py tracks/private/joins3_key.jsonl tracks/private/retr_plain_joins3.tsv results/nbr_plain_joins3.json
    python3 -I src/retr_index_baseline.py tracks/private/joins3_key.jsonl results/idxbase_joins3.json
    python3 -I src/retr_index_baseline.py tracks/private/joins_key_verified.jsonl results/idxbase_verified.json

Expected, joins at top 1 / 3 / 10 / 50 (neighbour joins; other joins):

| run | neighbour joins | other joins |
|---|---|---|
| frozen retriever, fresh pile | 5 / 6 / 6 / 8 of 10 | 1 / 1 / 2 / 4 of 12 |
| frozen retriever, old pile | 1 / 2 / 3 / 3 of 5 | 3 / 6 / 9 / 12 of 21 |
| plain retriever, fresh pile | 0 / 0 / 3 / 4 of 10 | 0 / 0 / 1 / 1 of 12 |
| plain retriever, old pile | 0 / 0 / 1 / 1 of 5 | 1 / 2 / 2 / 4 of 21 |
| index baseline, fresh pile | 10 / 10 / 10 / 10 of 10 | 0 / 0 / 1 / 1 of 12 |
| index baseline, old pile | 2 / 5 / 5 / 5 of 5 | 0 / 0 / 0 / 1 of 21 |

Numerical note: a repeat of the `--mod 10` run reproduced the file size and line count but not every byte; a small
number of scores differ in their last digits (floating-point summation). The comparison is recorded in
`results/packaging_repeat_m10.json`.

## 5. Decision rules (README section 5)

    python3 -I src/s2_decide_baseline.py tracks/private/retr_s2a_full.tsv tracks/private/dec_full_ratio.tsv ratio 1.5
    python3 -I src/s2_decide_baseline.py tracks/private/retr_s2a_full.tsv tracks/private/dec_full_z.tsv z 8
    python3 -I src/s2_decide_private_score.py tracks/private/joins_key_verified.jsonl tracks/private/dec_full_ratio.tsv results/dec_full_ratio.json tracks/private/dec_full_ratio_leads.tsv
    python3 -I src/s2_decide_private_score.py tracks/private/joins_key_verified.jsonl tracks/private/dec_full_z.tsv results/dec_full_z.json tracks/private/dec_full_z_leads.tsv

Expected pairs asserted: 83 and 122, none in the key.

The third rule, the frozen model (`tracks/S2b/`), is **not reproducible from this package alone**. Its fitted model and
document-frequency table are binary files that are not distributed; `build_df.py` rebuilds the table from the index,
but refitting the model needs development data that are not included. Its decision counts are given in
`results/dec_s2b_full.json` and `results/dec_s2b_joins3.json`. The recorded commands were:

    python3 -I tracks/S2b/decide.py tracks/private/joins/pile.jsonl tracks/private/retr_s2a_full.tsv tracks/private/dec_s2b_full.tsv
    python3 -I tracks/S2b/decide.py tracks/private/joins3/pile.jsonl tracks/private/retr_s2a_joins3.tsv tracks/private/dec_s2b_joins3.tsv

Re-ranking figures: `python3 -I src/s2_decide_rerank_eval.py <key.jsonl> <decisions.tsv>`.

## 6. Relation lookup

Needs National Library of Israel catalogue records for the asserted pairs (network access; the catalogue may have
changed since our run).

    python3 -I src/ids_for_relations.py tracks/private/joins_key_verified.jsonl tracks/private/dec_full_ratio.tsv tracks/private/dec_full_z.tsv > tracks/private/rel_ids.txt
    python3 -I src/nli_resolve.py --file tracks/private/rel_ids.txt
    python3 -I src/s2_decide_relation_score.py tracks/private/joins_key_verified.jsonl tracks/private/dec_full_ratio.tsv results/dec_rel_ratio.json tracks/private/dec_full_ratio_relpairs.tsv

## 7. Tests

    python3 -I tests/test_retr_corpus.py
    python3 -I tests/test_pgp_relations.py
    python3 -I tests/test_retr_neighbour.py

The second needs `data/corpus.sqlite` and `data/nli_meta.sqlite` (sections 1 and 6).
