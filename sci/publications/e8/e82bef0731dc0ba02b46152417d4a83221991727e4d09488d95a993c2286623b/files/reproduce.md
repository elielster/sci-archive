# Reproduce

Python 3.14 with numpy 2.5.5, numba 0.68.1, scipy 1.18.1, rapidfuzz 4.0.1, pillow and matplotlib. About 4 GB of memory. Each numeric step ran in about one minute or less on 3 cores.

1. Put these files in `data/`:
   - `midrash/Transcriptions.txt`, unpacked from doi:10.5281/zenodo.17734473 (zip md5 `30fd630604a8d6654d4feedcb11a9192`)
   - `bible/tanach.zip` from https://www.tanach.us/Books/Tanach.xml.zip (files dated 2026-10-18)
   - `lib/libraries.csv` from GenizahSearch commit `cb154c680e7d02ee9df8d4f7be19f6ee889f7d9a`
2. Put the scripts in `src/`. From the folder above it, run `python src/bible.py data/bible/tanach.zip data/bible/bible.json`, then `parse.py`, `align.py`, `chains.py` and `pairs.py`.
3. Run `rates.py` (shared line breaks by passage type) and `sample.py` (the random sample).
4. Labels: `sample.py` lists the image names in `results/label/urls.txt`. Get small images from the Cambridge image service into `data/thumb/`. `sheets.py` makes the numbered sheets. `unblind.py` holds the first labels. `big.py` and `audit.py` make the larger views. `final_rates.py` holds the corrected labels and gives the rates and intervals.
5. Run `joinsearch.py`, `viewpairs.py` and `decoys.py` for the join search, and `figure.py` for the chart.

`results/labels.csv` has every label, before and after correction. You can check the main result by opening the images for the 300 pairs in the `prose_8plus` rows of `results/sampled_pairs.csv`.
