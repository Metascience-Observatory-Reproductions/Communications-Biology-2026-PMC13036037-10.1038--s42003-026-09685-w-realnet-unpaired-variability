# Reproducing data in "Achieving more human brain-like vision via human EEG representational alignment" with a random number generator

**Summary**

- 27 cells of the column `Unpaired_output_layer` in sheet `Fig_S2B` of the paper's Supplementary Data 2 equal, at the printed six decimals, the output of `np.random.seed(42); np.random.normal(0.0166487, 0.0018, 45)` (spreadsheet rows 2 to 46).
- Nine more cells in rows 2 to 37 equal the generated value plus a whole number of thousandths (k from -4 to +4); they are not counted as reproduced. The last nine rows (38 to 46) are not reproduced.
- The paper calls these "numerical Source data for all graphs" and describes the Unpaired models as having "overall weaker variability". It does not say that any of the values were simulated.
- This is the only one of the sheet's 15 columns with short numbers (at most 5 significant digits against at least 12), and the sheet `Fig_S2D` is computed from it.

## Paper

Zitong Lu, Yile Wang and Julie D. Golomb, "Achieving more human brain-like vision via human EEG representational alignment", *Communications Biology* 9, article 463 (2026).
DOI: [10.1038/s42003-026-09685-w](https://doi.org/10.1038/s42003-026-09685-w). Europe PMC: [PMC13036037](https://europepmc.org/article/PMC/PMC13036037).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The article trains ten individualised "ReAlnet" models and control models. Sheet `Fig_S2B` of `42003_2026_9685_MOESM4_ESM.xlsx` (Supplementary Data 2) has 45 rows and 15 columns: ReAlnet, Unpaired and Scrambled models at layers V1, V2, V4, IT and the output layer. 45 is the number of pairs among ten models (Fig. 2 caption: "Each circle dot indicates a pair of two personalized ReAlnets or two human subjects"), but the sheet does not label its rows.

What the paper says about the values:

- Data availability: "The numerical Source data for all graphs in this paper can be found in Supplementary Dataset 1 and Dataset 2."
- Results, *Improved similarity to human EEG*: "additional analyses showed that Unpaired and Scrambled models lack the systematic increase in variability from layer V1 to V4 observed in ReAlnets and exhibit overall weaker variability (Supplementary Fig. 2B–D)".
- Methods, *Control experiments*: "unpaired EEG control: For each trial, the entire 17-channel × 20-timepoint trial-averaged EEG response matrix was preserved but randomly reassigned to a different image."
- Supplementary Information, legend of Supplementary Figure 2: "(B) Individual variability across model layers for ReAlnets, Unpaired models and Scrambled models."
- Seeds appear only for training ("Random seeds were fixed across training runs to ensure reproducibility", Methods, *Statistics and reproducibility*). No seed value and no simulated data are mentioned.

## Finding

The column behaves like draws from a normal distribution generated in Python with NumPy's legacy interface:

```python
import numpy as np
np.random.seed(42)
unpaired_output_layer = np.random.normal(0.0166487, 0.0018, 45)   # spreadsheet rows 2-46, printed to 6 decimals
```

- **Reproduced (27 cells).** Rows 2, 4, 6, 10 to 14, 16 to 21, 23, 25 to 35 and 37: the published number equals the draw rounded to six decimals (trailing zeros are not printed).
- **Offset by whole thousandths (9 cells).** Rows 3, 5, 7, 8, 9, 15, 22, 24 and 36 equal the rounded draw plus k thousandths (k = -3, +1, -2, +2, +4, -3, -2, -4, +4). Not counted as reproduced.
- **Not reproduced (9 cells).** Rows 38 to 46 (0.0395, 0.0328, 0.0312, 0.0397, 0.0409, 0.0012, 0.0035, 0.0051, 0.0023).
- Row 2 is the first draw after seeding. The 27 rows fix the mean to 0.01664867 to 0.01664879 and the standard deviation to 0.00179987 to 0.00180010; `replay.py` uses 0.0166487 and 0.0018.
- The detector's workbook screen, and a screen of all of `Fig_S2B` (`screen/`), reported only this column.
- The paper does not say the values of this column were simulated or drawn from a distribution.

Run `python replay.py`. It prints the three groups of rows and ends with the line `27 of 27 claimed cells reproduced`, and writes `compare.csv`. It exits non-zero if any claimed cell fails, or if a shifted row is not exactly a whole number of thousandths from the draw.

## Published vs generated values

Selected rows of `Unpaired_output_layer` from `compare.csv`, which has all 45 and the exact generated values (rounded to six decimals here).

| row | published | generated | published − generated | relation |
|---:|---:|---:|---:|---|
| 2 | 0.017543 | 0.017543 | 0.000000 | reproduced |
| 3 | 0.0134 | 0.016400 | -0.003000 | offset k = -3 |
| 4 | 0.017815 | 0.017815 | 0.000000 | reproduced |
| 5 | 0.02039 | 0.019390 | +0.001000 | offset k = +1 |
| 6 | 0.016227 | 0.016227 | 0.000000 | reproduced |
| 7 | 0.014227 | 0.016227 | -0.002000 | offset k = -2 |
| 8 | 0.021491 | 0.019491 | +0.002000 | offset k = +2 |
| 9 | 0.02203 | 0.018030 | +0.004000 | offset k = +4 |
| 10 | 0.015804 | 0.015804 | 0.000000 | reproduced |
| … | | | | |
| 15 | 0.010205 | 0.013205 | -0.003000 | offset k = -3 |
| … | | | | |
| 22 | 0.017287 | 0.019287 | -0.002000 | offset k = -2 |
| … | | | | |
| 24 | 0.01277 | 0.016770 | -0.004000 | offset k = -4 |
| 25 | 0.014084 | 0.014084 | 0.000000 | reproduced |
| 26 | 0.015669 | 0.015669 | 0.000000 | reproduced |
| … | | | | |
| 35 | 0.014745 | 0.014745 | 0.000000 | reproduced |
| 36 | 0.022129 | 0.018129 | +0.004000 | offset k = +4 |
| 37 | 0.014451 | 0.014451 | 0.000000 | reproduced |
| 38 | 0.0395 | 0.017025 | +0.022475 | not reproduced |
| 39 | 0.0328 | 0.013121 | +0.019679 | not reproduced |
| 40 | 0.0312 | 0.014258 | +0.016942 | not reproduced |
| … | | | | |
| 45 | 0.0051 | 0.016107 | -0.011007 | not reproduced |
| 46 | 0.0023 | 0.013987 | -0.011687 | not reproduced |

## Supporting observations (`python checks.py`)

1. **Precision.** `Unpaired_output_layer` has at most 5 significant digits (10 of 45 values have four or fewer decimals); every value in the other 14 columns has 12 to 15. In the whole workbook only `Fig_S1AB`, `Fig_S4` and `Fig_S11D` have other columns with at most 7 (accuracies and summary scores, 1 to 10 values each).
2. **Whole thousandths.** For all 36 rows 2 to 37 the published value minus the rounded draw is a whole multiple of 0.001 to within 3e-18: 27 rows at zero and 9 at k = -4 to +4. Rows 38 to 46 are 11 to 23 thousandths away from their draws.
3. **Parameters.** A grid search (step 1e-8) over the mean and standard deviation gives the ranges quoted above.
4. **Control seeds.** With the same mean and standard deviation, seeds 0 to 9999 other than 42 give at most 3 of the 36 rows within 5e-7 of a whole thousandth of the draw (seed 42: 36), and at most 1 row within 5e-7 of the draw itself (seed 42: 27).
5. **Missing small values.** The same seven rows (2, 17, 18, 34, 38, 39, 44) are below a quarter of the column median in the four other Unpaired columns and in `ReAlnet_output_layer`. `Unpaired_output_layer` is not small at any of them; its three small values are in rows 43, 44 and 46.
6. **Correlations.** Spearman correlations of `Unpaired_output_layer` with Unpaired V1, V2, V4 and IT: +0.10, +0.08, -0.01, +0.04. Among those four columns, neighbours correlate at +0.79, +0.48 and +0.85.
7. **Derived sheet.** `Fig_S2D` equals ReAlnet minus Unpaired in all five layers (largest deviation 1e-16), so it carries all 45 published `Unpaired_output_layer` values; `Fig_S2C` equals ReAlnet minus Scrambled. The legend assigns panel C to Unpaired and D to Scrambled, the opposite order.
8. **Means.** Output layer, rows 2 to 46: ReAlnet 0.019271, Unpaired 0.017378, Scrambled 0.014902. The 45 draws average 0.016259.

## Not explained

- Rows 38 to 46: nine values at three or four decimals that this recipe does not reproduce, nor does a screen of those nine values (`screen/out_tail`; with nine values it has little power).
- The nine offset rows: the digits after the third decimal are the draw's but the thousandths are not. The data do not show whether this reflects later edits or a transformation.
- Why this column alone has this form, and what the Unpaired output-layer values were before. Observations 5 and 6 show it lacks the pattern of the other Unpaired columns; that does not show how it was produced.

## Open checks

- The authors' code (https://github.com/ZitongLu1996/ReAlnet) was not examined for a seed-42 normal draw.
- Supplementary Figure 2B was not digitised, so it is not known whether the plotted Unpaired output-layer points are these 45 values.
- The earlier arXiv version of the work (arXiv:2401.17231) was not compared.

## Technical notes

- NumPy's legacy `RandomState` (Mersenne Twister, seed 42); `normal(loc, scale)` equals `loc + scale * standard_normal()`. The screen labels it `numpy_legacy:normal:even` and first reported only rows 25 to 35 (stream positions 23 to 33); rows 2 to 37 are positions 0 to 35 with no gap, and nothing is drawn before row 2.
- Nothing is MATLAB- or R-specific, so there is no `replay.m` or `replay.R`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-09).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 42003_2026_9685_MOESM4_ESM.xlsx [Fig_S2B], column 'Unpaired_output_layer' | `np.random.seed(42)`, then `np.random.normal(0.0166487, 0.0017999, 34)` | — | 23–33 | 11 of 11 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig_s2b_individual_variability.csv` | sheet `Fig_S2B` transcribed (45 rows, 15 columns, plus the spreadsheet row number) |
| `fig_s2c_s2d_differences.csv` | sheets `Fig_S2C` and `Fig_S2D` transcribed |
| `replay.py` | regenerates `Unpaired_output_layer` with NumPy and compares every cell; writes `compare.csv` |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and diff for the 45 rows |
| `screen/` | `rngdetect screen` inputs and outputs for the whole sheet and for rows 38 to 46 |
| `requirements.txt` | `numpy` (`checks.py` uses `openpyxl` for an optional workbook scan) |
| `sources/` | the workbook and Supplementary Information, not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by grants from the National Institutes of Health (R01-EY025648) and the National Science Foundation (NSF 1848939) to Julie D. Golomb."
