# JWST TTV survey receipt (`2610.19328`), filed under 2026-12-13

v0 receipt write-up for Y. Wu et al., "ExoEcho III: A JWST Survey for Transit Timing Variations of 37 Exoplanets" (2026), arXiv [2610.19328](https://arxiv.org/abs/2610.19328): Tables 4-6 refitted from the released per-planet timing tables.

- **Schema:** [Assay `schema/receipt-v0.md`](https://github.com/hffgzktbcc-blip/assay/blob/main/schema/receipt-v0.md).
- **Verdict (T2):** failed as a whole - 5 of 8 claims match (C1, C2, C3, C5, C8); C4, C6 and C7 `mismatch` under the registered rule (reported as FAIL, not relaxed). REVIEW1 signed off in `2610.19328-REVIEW1-signoff3.md` after three CHANGES REQUIRED rounds.
- **Files here:** `RECEIPT.md` and the REVIEW1 review/sign-off files only. The check code and its output live in Assay commit `03846888b3b3a3baa18cef1fffc97665416a5b5f` (`checks/paper-2610.19328/`, Assay PR #7, reproducing `check-output.txt` SHA-256 `2f06f202d0686f2cdff72eb513aa3bb4975725722e7fe8e325ecb88017aca870`); raw receipt triples and the paper HTML/text are not copied here.
- **Rerun:** `sh -c 'git clone https://github.com/hffgzktbcc-blip/assay && cd assay && git checkout 03846888b3b3a3baa18cef1fffc97665416a5b5f && python3 checks/paper-2610.19328/fetch_repo.py && python3 checks/paper-2610.19328/check.py'` (from Assay at `03846888b3b3a3baa18cef1fffc97665416a5b5f`, using the Python environment pinned in `RECEIPT.md`).
- **Provenance:** copied 2026-12-15 from the private science-orchestrator backup via read-only `gh api` GET; home-folder paths stripped and schema references now point to Assay. No numbers were changed.
