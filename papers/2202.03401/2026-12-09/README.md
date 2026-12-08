# Transit ephemerides receipt (`2202.03401`), filed under 2026-12-09

Copy of the paper-check receipt from `ounce-core` PR [#988](https://github.com/hffgzktbcc-blip/ounce-core/pull/988). The run was on 2026-12-08, natively, not inside ounce-core.

- **Paper:** E. S. Ivshina and J. N. Winn, "TESS Transit Timing of Hundreds of Hot Jupiters" (2022), arXiv [2202.03401](https://arxiv.org/abs/2202.03401), CC BY 4.0.
- **Data copies:** `table3.csv` and `table4.csv`, unchanged, by the same authors, from Zenodo [10.5281/zenodo.5904270](https://doi.org/10.5281/zenodo.5904270), CC BY 4.0.
- **Machine Check:** Could not check.
- **Science Check:** 247 of 324 refitted rows pass all seven pre-set marks under at least one reading. Claimed P and T0 match observations for 218 of 382 rows, do not match within reported errors for 102, could not be checked for 61, no observation for 1. 9 of 10 period changes reproduce; WASP-12 does not (error bar). The observations are those the paper fitted; none newer were tested. Not independently reviewed.
- **Rerun:** `python3 -I check.py .` (Python 3 standard library only); compare with `output.txt`.
