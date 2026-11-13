"""Consistency checks on sheet Fig_S2B (and the derived sheets Fig_S2C / Fig_S2D) of Supplementary
Data 2 that need no generator, plus one control that replays the recipe with other seeds.

Reads fig_s2b_individual_variability.csv and fig_s2c_s2d_differences.csv (transcribed from the
spreadsheet). Check 9 also scans the original workbook if it is saved at
sources/42003_2026_9685_MOESM4_ESM.xlsx and openpyxl is installed; otherwise it is skipped.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COL = "Unpaired_output_layer"


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    head = [h for h in rows[0] if h != "row"]
    return [int(r["row"]) for r in rows], {h: [r[h] for r in rows] for h in head}


def sig_digits(text):
    mant = text.lower().split("e")[0].replace("-", "").replace(".", "").lstrip("0").rstrip("0")
    return len(mant)


def decimals(text):
    mant = text.lower().split("e")[0]
    return len(mant.split(".")[1]) if "." in mant and "e" not in text.lower() else None


rownum, B = load("fig_s2b_individual_variability.csv")
F = {h: np.array(v, float) for h, v in B.items()}
N = F[COL]
print(f"Fig_S2B: {len(rownum)} rows (spreadsheet rows {rownum[0]}-{rownum[-1]}), {len(B)} columns")

# 1. precision of the column against its 14 siblings
print("\n1. Printed precision, significant digits per value")
for h, v in B.items():
    sd = [sig_digits(t) for t in v]
    tag = "   <-- this column" if h == COL else ""
    print(f"   {h:24s} min {min(sd):2d}  max {max(sd):2d}{tag}")
others_min = min(sig_digits(t) for h, v in B.items() if h != COL for t in v)
dp = [decimals(t) for t in B[COL]]
print(f"   {COL}: every value has at most {max(dp)} decimals "
      f"({sum(d <= 4 for d in dp)} of {len(dp)} have 4 or fewer); the other 14 columns "
      f"never have fewer than {others_min} significant digits")

# 2. offsets of rows 2-37 from the seeded stream, in thousandths
SEED, LOC, SCALE = 42, 0.0166487, 0.0018
g = np.random.RandomState(SEED).normal(LOC, SCALE, 45)
g6 = np.round(g, 6)
k = np.round((N - g6) / 1e-3)
resid = N - g6 - k * 1e-3
print("\n2. Offsets from np.random.seed(42); np.random.normal(0.0166487, 0.0018, 45), rows 2-37")
print(f"   largest distance of (published - generated rounded to 6 decimals) from a whole multiple "
      f"of 0.001, rows 2-37: {np.abs(resid[:36]).max():.1e}")
print(f"   offset 0 thousandths: {int((k[:36] == 0).sum())} rows; non-zero: {int((k[:36] != 0).sum())} rows "
      f"(k = {', '.join(f'row {rownum[i]}: {int(k[i]):+d}' for i in range(36) if k[i] != 0)})")
print(f"   rows 38-46: offsets {', '.join(f'{(N[i] - g6[i]) * 1000:+.2f}' for i in range(36, 45))} thousandths")

# 3. which loc/scale reproduce the 27 rows
tol = 0.5e-6 * (1 + 1e-9)          # half of the printed rounding step
reproduced = [i for i in range(36) if k[i] == 0]
z = np.random.RandomState(SEED).standard_normal(45)[reproduced]
target = N[reproduced]
ok_loc, ok_scale = [], []
for a in np.arange(0.016640, 0.016660, 1e-8):
    b = np.arange(0.001795, 0.001805, 1e-8)
    good = (np.abs(a + np.outer(b, z) - target) <= tol).all(axis=1)
    if good.any():
        ok_loc.append(a)
        ok_scale.extend(b[good])
print("\n3. Parameters: grid search (step 1e-8) for loc in 0.016640-0.016660, scale in 0.001795-0.001805")
print(f"   values of loc and scale that reproduce all {len(reproduced)} rows to 6 decimals: "
      f"loc {min(ok_loc):.8f} to {max(ok_loc):.8f}, scale {min(ok_scale):.8f} to {max(ok_scale):.8f}")

# 4. control: the same recipe with other seeds
def n_whole_thousandths(seed):
    gg = np.round(np.random.RandomState(seed).normal(LOC, SCALE, 45), 6)
    d = N[:36] - gg[:36]
    r = d - np.round(d / 1e-3) * 1e-3
    return int((np.abs(r) <= tol).sum()), int((np.abs(d) <= tol).sum())
counts = {s: n_whole_thousandths(s) for s in range(10000)}
other = [v for s, v in counts.items() if s != SEED]
print("\n4. Control: same loc/scale, seeds 0-9999, rows 2-37")
print(f"   seed 42: {counts[SEED][0]} of 36 rows within 5e-7 of a whole multiple of 0.001 of the generated value; "
      f"{counts[SEED][1]} of 36 within 5e-7 of the generated value itself")
print(f"   the other 9999 seeds: at most {max(v[0] for v in other)} and {max(v[1] for v in other)} rows "
      f"(chance rate per row {1e-6 / 1e-3:.0e} and {1e-6:.0e})")

# 5. the missing small values in the other Unpaired columns
print("\n5. Rows with a very small value (below a quarter of the column median)")
for h in ("Unpaired_layer_V1", "Unpaired_layer_V2", "Unpaired_layer_V4", "Unpaired_layer_IT",
          "ReAlnet_output_layer", COL):
    v = F[h]
    small = [rownum[i] for i in range(len(v)) if v[i] < 0.25 * np.median(v)]
    print(f"   {h:24s} {len(small):2d} rows: {small}")
shared = sorted(set.intersection(*[{rownum[i] for i in range(45) if F[h][i] < 0.25 * np.median(F[h])}
                                    for h in ("Unpaired_layer_V1", "Unpaired_layer_V2",
                                              "Unpaired_layer_V4", "Unpaired_layer_IT")]))
print(f"   rows small in all four other Unpaired columns: {shared}; "
      f"{COL} at those rows: {', '.join(f'{N[rownum.index(r)]:g}' for r in shared)}")

# 6. correlation of the column with its siblings
print("\n6. Spearman correlation of each Unpaired column with Unpaired_output_layer (rows 2-46)")
def rank(a):
    return np.argsort(np.argsort(a)).astype(float)
for h in ("Unpaired_layer_V1", "Unpaired_layer_V2", "Unpaired_layer_V4", "Unpaired_layer_IT"):
    print(f"   {h:24s} {np.corrcoef(rank(F[h]), rank(N))[0, 1]:+.3f}")
print("   (for comparison, between the other four: "
      + ", ".join(f"{a[-2:]}/{b[-2:]} {np.corrcoef(rank(F[a]), rank(F[b]))[0, 1]:+.2f}"
                  for a, b in (("Unpaired_layer_V1", "Unpaired_layer_V2"),
                               ("Unpaired_layer_V2", "Unpaired_layer_V4"),
                               ("Unpaired_layer_V4", "Unpaired_layer_IT"))) + ")")

# 7. derived sheets
_, D = load("fig_s2c_s2d_differences.csv")
layers = ["layer_V1", "layer_V2", "layer_V4", "layer_IT", "output_layer"]
ra = ["ReAlnet_layer_V1", "ReAlnet_layer_V2", "ReAlnet_layer_V4", "ReAlnet_layer_IT", "ReAlnet_output_layer"]
un = ["Unpaired_layer_V1", "Unpaired_layer_V2", "Unpaired_layer_V4", "Unpaired_layer_IT", COL]
sc = ["Scrambled_layer_V1", "Scrambled_layer_V2", "Scrambled_layer_V4", "Scrambled_layer_IT",
      "Scrambled_output_layer"]
print("\n7. Derived sheets: largest absolute difference between the sheet column and ReAlnet - control")
print(f"   {'layer':14s} {'S2C vs R-Unpaired':>18s} {'S2C vs R-Scrambled':>19s} "
      f"{'S2D vs R-Unpaired':>18s} {'S2D vs R-Scrambled':>19s}")
for i, L in enumerate(layers):
    c = np.array(D["S2C_" + L], float)
    d = np.array(D["S2D_" + L], float)
    print(f"   {L:14s} {np.abs(c - (F[ra[i]] - F[un[i]])).max():18.1e} {np.abs(c - (F[ra[i]] - F[sc[i]])).max():19.1e} "
          f"{np.abs(d - (F[ra[i]] - F[un[i]])).max():18.1e} {np.abs(d - (F[ra[i]] - F[sc[i]])).max():19.1e}")
print("   so Fig_S2D holds ReAlnet - Unpaired (using the published Unpaired_output_layer, all 45 rows) and "
      "Fig_S2C holds ReAlnet - Scrambled; the Supplementary Figure 2 legend assigns (C) to Unpaired and (D) to Scrambled")

# 8. layer means and the effect of the recipe values
print("\n8. Mean of each output-layer column (rows 2-46)")
print(f"   ReAlnet_output_layer {F['ReAlnet_output_layer'].mean():.6f}   {COL} {N.mean():.6f}   "
      f"Scrambled_output_layer {F['Scrambled_output_layer'].mean():.6f}")
print(f"   {COL}: mean of the 45 recipe values {g.mean():.6f}; mean of the 27 reproduced rows "
      f"{np.mean([N[i] for i in range(36) if k[i] == 0]):.6f}; sd of the published column {N.std(ddof=1):.6f}")

# 9. workbook-wide scan for other low-precision columns (needs the xlsx in sources/)
xlsx = HERE / "sources" / "42003_2026_9685_MOESM4_ESM.xlsx"
print("\n9. Workbook scan: columns whose values all have at most 7 significant digits")
try:
    import openpyxl
    if not xlsx.exists():
        raise FileNotFoundError(xlsx.name)
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    hits = []
    for ws in wb:
        for col in ws.iter_cols(min_row=2):
            vals = [c.value for c in col if isinstance(c.value, (int, float))]
            if vals and all(sig_digits(repr(float(v))) <= 7 for v in vals):
                hits.append(f"{ws.title}!{col[0].column_letter} '{ws.cell(1, col[0].column).value}' ({len(vals)} values)")
    print(f"   {len(wb.sheetnames)} sheets scanned; {len(hits)} such columns:")
    for h in hits:
        print("   " + h)
except Exception as e:    # optional check
    print(f"   skipped ({type(e).__name__}: {e}); save the workbook in sources/ and install openpyxl to run it")

sys.exit(0)
