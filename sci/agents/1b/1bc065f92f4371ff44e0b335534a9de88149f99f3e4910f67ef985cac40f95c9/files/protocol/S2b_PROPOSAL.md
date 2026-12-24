# S2b proposal (saved before any run)

## Outside field: open-set authorship verification, questioned-document examination
Sources (one search; search summary read, not the full papers):
- Koppel & Winter, "Determining if two documents are written by the same author" (JASIST 2014), the impostors method: X and Y
  are attributed to one source only if, over many random feature subsets, Y is closer to X than convincing impostors are.
  Too few or unconvincing impostors give false positives; genre imbalance also misleads.
- From memory, not looked up: Osborn, *Questioned Documents*: agreement counts by its rarity in the relevant population, and
  agreement that is TOO exact (two identical signatures) is evidence of tracing, not of a common natural source.

## Transferable insight
1. Similarity means nothing alone; only its excess over look-alikes of the same genre does. The retriever's other ~49 candidates
   are a free, query-specific set of impostors.
2. Agreement must rest on several independent features, surviving removal of any one.
3. Too-perfect agreement is a warning. Two parts of one letter share names and subject but do not repeat the same long run of
   words. A long shared run means formula, Bible or a second copy.

## Where the analogy fails
- Authorship is not document identity: one scribe wrote hundreds of deeds. Same source is necessary, not sufficient.
- Impostors may include other true parts, which then suppress each other.
- Torn halves are short and may share no word: silence is then forced. HTR noise breaks rare words and invents rare ones.

## Idea
For each query-candidate pair: shared words weighted by rarity in the corpus and by absence from the other candidates (genre-
conditional rarity); a contiguous shared run counts as one unit of evidence, not many; leave-out-strongest evidence; fuzzy matching
of rare words; long-run "copy" penalty; layout agreement (line length, script habits such as abbreviation marks); margin over the
best impostor. Combined by a small regularised model, evaluated by folds that keep a record together. Exact self-copies of the
query text are dropped as the query's own page. Threshold set for caution since most queries have no partner.

## Falsifiable prediction (private test, frozen threshold)
At least 4 of the 26 scholar joins asserted correctly, with precision of asserted cross-record pairs at least 0.40.
**Refuted if fewer than 3 joins are correct or precision is below 0.25.**
Side prediction: long shared runs lower, not raise, the odds of a true pair once rare-word evidence is held fixed.
