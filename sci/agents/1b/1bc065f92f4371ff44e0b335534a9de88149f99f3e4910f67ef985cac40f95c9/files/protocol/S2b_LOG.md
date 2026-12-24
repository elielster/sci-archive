# S2b log (24 Dec 2026)

PROPOSAL.md was saved before any run and is unchanged. SHARE_1.md and S2a/LOG.md were read after it. Nothing private opened.
sha256: decide.py f275f6a4fbc8be4a..., model.pkl c5a6589da8950c5a..., df.npz ee9758de7e34a0c1...
Files needed at test time: decide.py, model.pkl, df.npz, data/midrash.sqlite, .venv (pickle is tied to its scikit-learn version).

## Resources (track_run.py)
| job | wall s | peak MiB |
|---|---|---|
| build_df.py (hashed document frequency, 140,207 pages) | 31.1 | 70 |
| decide.py, first 20 queries (features) | 1.0 | 58 |
| decide.py, 390 queries, features only | 8.9 | 71 |
| same, torn | 6.2 | 69 |
| compare.py (all model variants) | 4.6 | 173 |
| final_train.py | 9.7 | 174 |
| **decide.py final, 390 queries** | 12.3 | 167 |
Linear extrapolation to 1,212 queries: about 40 s (not measured). Cost is linear in query-candidate pairs.

## Scores by src/s2_decide_score.py
OOF = out-of-fold, 5 folds, a record never on both sides. In-sample = the shipped model on its own training queries.
| run | accepted | correct | precision | queries | pairs at p>=0.99 | at p>=0.95 |
|---|---|---|---|---|---|---|
| logistic, all features, OOF, first try | 1 | 1 | 1.0 | 1 | 1 | 1 |
| logistic, retriever score only, OOF | 4 | 4 | 1.0 | 4 | 4 | 4 |
| logistic, torn halves, no retriever score, OOF | 0 | 0 | - | 0 | 0 | 0 |
| **boosted trees, final features, OOF = dev_out.tsv** | 31 | 28 | 0.903 | 28 (19 records) | 15 | 26 |
| shipped decide.py, IN-SAMPLE (optimistic) | 55 | 55 | 1.0 | 44 | 56 | 59 |
| shipped, --thr strict, IN-SAMPLE | 29 | 29 | 1.0 | 19 (9 records) | same ranking | |
| shipped, --tear, model trained on the untorn versions of these queries (optimistic) | 13 | 11 | 0.846 | 11 | 3 | 3 |
dev_out.tsv holds OOF decisions; running decide.py on the development set gives the in-sample row instead.

## Correct pairs when N wrong pairs are allowed (OOF, compare.py and final_train.py)
| variant | 0 | 1 | 3 | 5 | 10 | 20 |
|---|---|---|---|---|---|---|
| retriever ratio only | 8 | 8 | 14 | 14 | 19 | 32 |
| logistic, all | 1 | 6 | 11 | 16 | 25 | 41 |
| logistic + torn training | 3 | 8 | 13 | 14 | 23 | 37 |
| logistic without longrun / copyfrac | 2 / 1 | 5 / 12 | 14 / 19 | 23 / 19 | 26 / 30 | 43 / 47 |
| boosted trees, all | 15 | 15 | 27 | 27 | 36 | 61 |
| boosted + logistic | 3 | 10 | 22 | 32 | 40 | 61 |
| **boosted, no absolute retriever score (final)** | 15 | 26 | 28 | 30 | 32 | 63 |
| boosted, no retriever score at all | 11 | 11 | 21 | 35 | 51 | 64 |
| boosted, no impostor features | 4 | 7 | 10 | 10 | 15 | 32 |
| boosted, no layout features | 0 | 27 | 30 | 31 | 37 | 55 |
| torn halves, logistic, no retriever score | 4 | 5 | 5 | 9 | 10 | 17 |
Remaining single-feature ablations of the logistic model are printed by compare.py. Differences of a few pairs are noise.

## Findings
- Impostor features (margin, z, retriever ratio) are the useful transfer: without them 10 instead of 28 correct at 3 wrong. The
  genre-conditional word weights stay in both arms, so this ablation covers only part of the impostor idea.
- Side prediction (long shared runs lower the odds): **not supported.** The logistic weight of longrun is positive (+0.66),
  copyfrac slightly negative (-0.15). The proxy has few second copies, so it tests this weakly.
- Error reading (22 pairs of the logistic model, 8 of the final): most "wrong" pairs are lists of the same charity or rent series, or letters
  with much shared content. Some look like the same dossier in another record. These are unverified impressions
  from transcriptions; no score was adjusted for them. Worth an image or catalogue check:
  uid 5d2a86cc with page_id 486920; uid 9a5fc21f with page_id 543259; uid 726d50e5 with page_id 830330 (calendar dispute).

## Changes after the proposal
1. Logistic model replaced by boosted trees (mean of the 5 fold models) after it lost to the retriever score alone.
2. Absolute retriever score removed because it depends on corpus size. Chosen before its score was seen.
3. No random feature subsets as in the impostors method; "strongest evidence left out" is one feature instead.
4. Default threshold = OOF score with 3 wrong pairs on 390 queries; strict = OOF score with 0 wrong.
5. Near-copies of the query (Jaccard of words > 0.8) are dropped. None occurred in the development candidates.

## Limits
- Model, features and threshold were chosen on the same 390 queries after about 20 variants. OOF does not remove that selection.
- 3 wrong per 390 queries scales to about 9 per 1,212 if the rate carries over. With that, precision 0.40 needs about 6 correct
  assertions. The threshold comes from fold models and is applied to their mean, which shifts it by an unmeasured amount.
- The proxy is same-record sides; 67 % of queries have a partner in the list, against about 1 % of queries in the private test.
- Torn halves were made by line count (query upper half, candidate lower half), with the retriever score still from whole pages.
