# Starlink TLE trust receipt (`2605.19850`), filed under 2026-12-13

v0 receipt write-up for D. Jankovic, "How long can you trust a Starlink TLE?" (2026), arXiv [2605.19850](https://arxiv.org/abs/2605.19850): Tables 2, 5, 6, 10 and 11 recomputed from the released sweep outputs (Zenodo [10.5281/zenodo.20370326](https://doi.org/10.5281/zenodo.20370326)).

- **Schema:** [Assay `schema/receipt-v0.md`](https://github.com/hffgzktbcc-blip/assay/blob/main/schema/receipt-v0.md).
- **Verdict (T2):** failed as a whole - 8 of 10 claims match (C1-C6, C7a, C8a); C7b `could_not_check` (50 m/200 m run parquets not released) and C8b `mismatch` (paper prose vs release). The pre-registered negative control did not flip (lead L1). REVIEW1 signed off in `2605.19850-REVIEW1-signoff2.md`.
- **Files here:** `RECEIPT.md` and the REVIEW1 review/sign-off files only. The check code and its output live in Assay commit `d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f` (`checks/paper-2605.19850/`, reproducing `check-output.txt` SHA-256 `04652c74677c3a11f7a732553102210a5a56af3a6b8e648b064b959adb6c84a3`); raw receipt triples and the paper HTML/text are not copied here.
- **Rerun:** `sh -c 'git clone https://github.com/hffgzktbcc-blip/assay && cd assay && git checkout d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f && python3 checks/paper-2605.19850/fetch_data.py && python3 checks/paper-2605.19850/check.py'` (from Assay at `d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f`, using the Python environment pinned in `RECEIPT.md`).
- **Provenance:** copied 2026-12-15 from the private science-orchestrator backup via read-only `gh api` GET; home-folder paths stripped and schema references now point to Assay. No numbers were changed.
