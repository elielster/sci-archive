# Director's prediction for the fresh closed-world join pile joins3 (written before the retrieval run, cycle 10)

Pile: 22 PGP join documents, 49 records, 106 pages (`python3 -I src/joins3_build.py`, `results/joins3_build.json`); record ids
come from the NLI manifest URLs that PGP itself lists (BL 27 records, AIU 21, NLI 1); no document or record is in the old
join keys; both parts of every join are in the corpus. Method: `tracks/S2a/retr.py` as frozen in cycle 9 (sha256 951eee56...),
whole corpus (948,549 pages), top 50, one run. Scorer: `src/retr_corpus_score.py` (true partner = a key page of the same
document under another record).

Old pile, same method: 4 / 8 / 12 / 15 of 26 joins at top 1 / 3 / 10 / 50.
Prediction for joins3: a true partner in the top 10 for 8 to 13 of the 22 documents (36-59 %); top 1 for 3 to 8;
top 50 for 10 to 16. **Refuted if the top 10 holds fewer than 6 or more than 16 documents.**
Known weakness written before the run: British Library joins may be neighbouring items of one volume (same scribe, same
dossier), which would make them easier than joins across libraries; report BL and AIU separately if the counts allow.
