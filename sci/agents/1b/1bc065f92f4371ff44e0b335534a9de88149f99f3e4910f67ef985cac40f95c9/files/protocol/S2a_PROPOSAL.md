# S2a proposal (saved before any run)

## The change
Replace the capped rare-feature cosine by an **exhaustive, background-corrected evidence score**, computed page by page
while the corpus streams past. No posting lists, hence no need for a small absolute df cap.
1. Pass 1: exact df of query features only (words and in-word 4-grams), page lengths.
2. Pass 2: each block of pages is multiplied (sparse) with ALL queries; a bounded top list per query is kept.
   Features are cut only above a share of the corpus (5 %), so the same method runs at every N.
3. Score = sum of idf^2 over shared features, with BM25-style length damping (b = 0.5) instead of a cosine norm.
4. Hub correction: from each candidate's score subtract its own background level, the mean of its 4th to 13th best scores
   over the query batch. A page of common formulae scores well against many queries; a true partner only against its own.
5. A candidate that covers over half of the query's evidence mass is the same image catalogued twice: dropped.

## Why it should survive 100-fold more decoys
A fixed cap deletes names and trades as N grows; a relative cap does not. Moderately common words add up over a page, and that
sum grows with the shared content, while the best chance sum among N decoys grows only slowly with N. The decoys that do
win are systematically those with formulae, and step 4 lowers exactly them. 4-grams tolerate one wrong letter.

## Where it will fail
Partners that share little text (torn left / right halves, address sides); very short pages; other documents of the same scribe,
court or family; a query batch that is small or of mixed genre (step 4 then has a poor background).

## Falsifiable numbers
- Full corpus (948,549 pages), verified joins: **at least 8 of 26 in the top 10; refuted below 6.** Baseline 3.
- Development proxy at mod 10: more queries in the top 10 than the baseline; refuted if not.
- Step 4 is refuted if switching it off gives equal or better top 10 on the proxy at mod 10.
- Diagnosis: the baseline with cap 20 at mod 10 loses at least a fifth of the top-10 hits of cap 200; otherwise my reading of the
  cap is wrong.
- Cost: under 400 MiB, under 20 minutes at full scale.
