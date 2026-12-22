# Receipt: analogue Hawking radiation, truncated-Wigner run (2 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Could not check.** The folder records no run under ounce-core and no emulator comparison: it archives a native simulation on Linux x86_64, and PROVENANCE.md records no runner commit. |
| **Science Check, reproducibility** | **Repeated on one machine only.** The whole run was done twice with the same seed (2026) on the same machine with 4 worker processes, and all three .npz files were byte-identical. It was not tested on another CPU, another numpy/FFT build or another worker count, where bitwise equality is not guaranteed (MANIFEST.txt). |
| **Science Check, rerun** | **Could not check.** PROVENANCE.md says not rerunnable: no exact rerun command is archived and the simulation script lives in ounce-core; the MANIFEST names older squashed development commits. |

This folder archives one run of the truncated-Wigner analogue Hawking simulation, its 6-panel figure, the ridge statistics and the self-test output. It records no independent check of the physics.

## Rerun it

- Date: 2026-12-02 (archive date; the folder records no timezone).
- ounce-core commit: not recorded in this folder.
- Dev commits named in the MANIFEST: `890d26c` (data), `d10f910` (figure rendering), `61904a5` (self-test).
- Environment: Linux x86_64; Python 3.13.18, numpy 2.5.3, scipy 1.18.1, matplotlib 3.11.2 (MANIFEST.txt).
- The MANIFEST records the commands it used; the script revision they need is not archived:

```
python3 -I hawking_tw.py selftest --out-dir out
python3 -I hawking_tw.py run --samples 2000 --tmax 150 --dpi 220 --out-dir out
```

- File hashes: MANIFEST.txt lists sha256 for all 8 files.

## Limits of this check

- One machine, one seed, one worker count; bitwise reproducibility elsewhere is not shown.
- The environment of the .npz data is only the MANIFEST line: no Python/numpy/scipy versions were archived with the data.
- Not independently reviewed.
