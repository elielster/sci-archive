# S2a critique (written before any run; no private file opened)

## 1. "Retrieval does not survive the archive" is confounded with the df cap
The corpus table keeps `maxdf = 200` fixed while N grows 780-fold. The cap as a share of the corpus is therefore not one
method at four sizes but four different methods:
| N | cap / N | top 10 of 26 |
|---|---|---|
| 1,212 | 16.5 % (practically no cap) | 18 |
| 13,281 | 1.5 % | 12 |
| 98,313 | 0.20 % | 8 |
| 948,549 | 0.021 % | 3 |
At full scale any word found on more than 200 of 948,549 pages is deleted: most personal names, places, trades and
commodities, i.e. the words two halves of a deed can share. What survives is HTR noise, hapax-like errors and rare
literary words. So the query itself is changed, not only the crowd around it. The loss is also not "a third per tenfold":
it is 33 %, 33 %, then 63 %. The last step is the one where the cap bites hardest.
Three things change at once from row to row: decoys, surviving features, and norms (the norm also counts only features
under the cap, so a long page made of ordinary words gets a tiny norm and is promoted by two shared rarities).
**Separating test:** hold N fixed (98k) and set the cap to 20 / 200 / 2000 (0.02 % / 0.2 % / 2 %). If cap 20 at 98k already
falls towards the full-scale row, the feature loss is a main cause; if the three agree, it is competition. A second arm:
hold the cap share fixed and grow N. Neither was reported.

## 2. The c4 gain has two explanations
"4-grams with a high cap" changed feature type and cap together. The 2x2 (words / wc4 x low / high relative cap) is missing.
Without it one cannot say whether HTR noise tolerance or the cap did the work.

## 3. Duplicated records are scored as errors
A second catalogue entry for the query's own image takes rank 1 legitimately; a second entry for the PARTNER's image is a
correct answer scored as wrong. Both appear only when the full corpus is present, so they imitate a scale effect.
**Test:** report the rank after dropping near-identical text to the query, and count partner duplicates as hits.
Few duplicates per query cannot explain ranks beyond 50, though: 21 of 26 joins miss the top 50.

## 4. HTR noise on cursive hands is not measured
Noise lowers the shared evidence at every N, so it cannot by itself explain a fall with N, but it decides how much margin
there is to lose. **Test:** at fixed N, compare hit rate by share of query tokens that are known corpus words.

## 5. Small numbers
3 of 26 has a 95 % interval of about 2-30 %; 13 against 14 at top 1 (tf-idf against A) is nothing. A join is hit when ANY of
its pages hits, so joins with many pages are favoured; page-level rates and the number of pages per join should be shown.
The same 26 joins have now been used to compare modes, caps and scores: the 8 -> 14 gain is a selected figure.

## 6. Tracks
- A, B: the core idea (bridging witness) cannot act on unique texts, as A's own IDEA.md says. Their documentary retrieval numbers
  come from the composition features, i.e. from an ordinary rare-word model. "Converged on the same mechanism" is
  true of the literary regime only. B states that the ablation without the bridge was not done; A left no LOG.md.
- A, B: crowding / rank features depend on pile size and were fitted on 1,525 pages; they do not transfer to 948,549.
- B: the eval pile was run twice with different thresholds (770, then 204 accepted). The threshold came from training scores,
  but it is a second look and the 0.985 should carry that note.
- C: 31 settings on one pile without a held-out part; the chain rule is worth one pair at the accept threshold and more
  deeper in the ranking (59 against 50 of the top 150), which is where a retriever lives. This part was undersold.
- C: `D = 12` is another absolute cap, with the same scale problem as section 1.

## 7. SHARE_1 reading
- Point 2 ("no text-only method decides") holds for the four built, at one pile size, not for text in general.
- Point 4 treats memory as solved by streaming postings; it is solved only BECAUSE of the low cap. Postings are not needed at
  all: a page can be scored against all queries when it passes and forgotten.
- The pile's decoys are same-genre documents, the corpus is mostly literary. Rows 2-4 therefore add mostly EASY decoys, which
  makes a pure competition story less likely, not more.

## 8. The new proxy
Two sides of one sheet share hand, people, subject and image series; torn halves may share only a hand and a topic. Records with
a literary or repeated text, or with several images of one side, will look like hits for the wrong reason.
