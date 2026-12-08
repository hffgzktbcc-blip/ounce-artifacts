# Low-Thrust Lunar Orbit Receipt (`s42496`) — 2026-12-08

Archived copy of the rerunnable paper-checker receipt from `ounce-core` PR [#975](https://github.com/hffgzktbcc-blip/ounce-core/pull/975) (merged at `1fa46d0`).

- **Paper:** L. De Leo and M. Pontani, *Aerotecnica Missili & Spazio* (2022), DOI [`10.1007/s42496-022-00122-9`](https://doi.org/10.1007/s42496-022-00122-9), Table 2.
- **Files:** [`CLAIMS.md`](CLAIMS.md), [`check.py`](check.py) (Python 3 standard library only), [`RECEIPT.md`](RECEIPT.md).
- **Honest verdict:** Table 2 **does not reproduce under any reading tried** (`0` of `4` rows pass the pre-set tolerances across `48` mirrored-thrust readings). Orbit `(a)` is a near miss (`C0=3.16978` closes to `< 1 m` at the printed distance, with period `27.21 d` vs `27.4 d`); rows `(b)`, `(c)`, and `(d)` do not close within tolerance.
- **Rerun independently:** `python3 -I check.py` (about 7 minutes on 8 cores; verified byte-identical `RECEIPT.md` output SHA-256 `8ee5f2322f82e85fecfafdfc4573ff79180a28e18341bda3be5b5fd8bca7c22e`).
