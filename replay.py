"""Regenerate the 'Unpaired_output_layer' column of sheet Fig_S2B (Supplementary Data 2) from
a seeded NumPy generator and compare it with the published values.

Recipe (NumPy legacy API, as in `np.random.seed(42)`):

    np.random.seed(42)
    values = np.random.normal(0.0166487, 0.0018, 45)     # spreadsheet rows 2-46

The published values are printed with up to 6 decimals. Three groups of rows result:

  * CLAIMED  (27 rows): the published value equals the generated value rounded to 6 decimals.
  * SHIFTED  ( 9 rows): the published value equals the generated value, rounded to 6 decimals,
                        plus a whole number of thousandths (k * 0.001, k between -4 and +4).
                        These are NOT counted as reproduced.
  * TAIL     ( 9 rows): rows 38-46, not reproduced by this recipe.

The script exits non-zero unless all CLAIMED rows reproduce and the SHIFTED rows are exactly
the stated whole-thousandth offsets. It writes compare.csv (row, published, generated, diff).
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

SEED, LOC, SCALE, N_DRAWS, DECIMALS = 42, 0.0166487, 0.0018, 45, 6
FIRST_ROW = 2                                   # spreadsheet row of draw 0

SHIFTED = {3: -3, 5: 1, 7: -2, 8: 2, 9: 4, 15: -3, 22: -2, 24: -4, 36: 4}   # row -> k (thousandths)
TAIL = list(range(38, 47))
CLAIMED = [r for r in range(2, 38) if r not in SHIFTED]

rows = list(csv.DictReader(open(HERE / "fig_s2b_individual_variability.csv", encoding="utf-8")))
published = {int(r["row"]): float(r["Unpaired_output_layer"]) for r in rows}
assert sorted(published) == list(range(2, 47)), "expected spreadsheet rows 2-46"

np.random.seed(SEED)
draws = np.random.normal(LOC, SCALE, N_DRAWS)
generated = {FIRST_ROW + i: float(v) for i, v in enumerate(draws)}

TOL = 0.5 * 10.0 ** -DECIMALS * (1 + 1e-9)      # half of the printed rounding step

out = []
for r in range(2, 47):
    p, g = published[r], generated[r]
    d = p - g
    out.append({"row": r, "published": repr(p), "generated": repr(g),
                "diff": "0" if d == 0 else f"{d:.2e}"})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["row", "published", "generated", "diff"])
    w.writeheader()
    w.writerows(out)

n_ok = sum(abs(published[r] - generated[r]) <= TOL for r in CLAIMED)
print(f"Unpaired_output_layer, Fig_S2B: np.random.seed({SEED}); np.random.normal({LOC}, {SCALE}, {N_DRAWS})")
print(f"rows 2-37: {len(CLAIMED)} claimed rows reproduced at {DECIMALS} decimals: {n_ok} of {len(CLAIMED)}")

shift_ok = 0
print("rows that differ from the generated value by whole thousandths (not counted as reproduced):")
for r, k in sorted(SHIFTED.items()):
    resid = published[r] - (round(generated[r], DECIMALS) + k * 1e-3)
    good = abs(resid) < 1e-12
    shift_ok += good
    print(f"  row {r:2d}: published {published[r]!r:<10} generated {generated[r]:.7f}  k = {k:+d}  "
          f"residual after the shift {resid:.1e}")
print(f"  {shift_ok} of {len(SHIFTED)} shifted rows equal the generated value plus k * 0.001")

print("tail rows (not reproduced):")
for r in TAIL:
    print(f"  row {r:2d}: published {published[r]!r:<8} generated {generated[r]:.7f}")

print(f"{n_ok} of {len(CLAIMED)} claimed cells reproduced")
sys.exit(0 if (n_ok == len(CLAIMED) and shift_ok == len(SHIFTED)) else 1)
