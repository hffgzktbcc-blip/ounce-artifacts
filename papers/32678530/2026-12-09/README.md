# RECOVERY dexamethasone receipt (`32678530`), filed under 2026-12-09

Copy of the paper-check receipt from `ounce-core` PR [#1006](https://github.com/hffgzktbcc-blip/ounce-core/pull/1006) (merge `d4d6d73`), plus a fresh re-run done the same day for this folder.

- **Paper:** RECOVERY Collaborative Group, "Dexamethasone in Hospitalized Patients with Covid-19", N Engl J Med 2021, PubMed [32678530](https://pubmed.ncbi.nlm.nih.gov/32678530/). The paper is copyrighted; only the numbers printed in its PubMed abstract are used, as facts. No paper text is stored here.
- **Machine Check:** Matched on all three ounce-core engines. The same 809 bytes came out of the plain interpreter, Tier-3, Tier-4 and a real Apple M3 (Docker arm64), both in the original receipt and in the re-run in `rerun-2026-12-09-1508.txt` (output SHA-256 `dd769a0d...717ac` four times).
- **Science Check, counts:** 2 of 2 percentages reproduce (482 of 2104 is 22.9%; 1110 of 4321 is 25.7%).
- **Science Check, headline and subgroups:** Could not check. The paper's age-adjusted rate ratio needs each patient's age, and the abstract gives no subgroup counts.
- **Rerun:** `zig cc -target aarch64-linux-musl -O2 -static -o check.elf check.c -lm`, then `ounce-core run-elf check.elf --cpu=tier4 --deterministic` (also `tier3`, `interpreter`); compare with `output.txt`.

## Limits

- One tiny program, one Mac, one run per engine. The Mac and the emulator are both ARM64, and the engines share one decoder, so this is regression evidence, not independent proof.
- The re-run used the ounce-core v1.0.1 release binary on this Mac, not the exact commit named in the receipt (`347cd2e`). Its instruction count is 37,456; the receipt says 38,231 for its build. The rebuilt `check.elf` hash is also different from the receipt's (`95226b9f...c5945c23` against `d56b6ab5...0556`). The printed output is identical, but I did not work out why the two builds differ, so I could NOT check that the receipt's exact ELF was re-run.
- Counts came from the abstract, not the paper's tables. Not independently reviewed.
- `RECEIPT.md` is a verbatim copy, so its line "No evidence PR in ounce-artifacts yet" is out of date: this folder is that evidence.
