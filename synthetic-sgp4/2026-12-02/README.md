# Synthetic SGP4 inputs, 2 Dec 2026

20,000 synthetic two-line element sets in 8 shards of 2,500, made by `gen_tles.py` with seed 20261202 (`python3 gen_tles.py OUT`, standard library only; same seed gives the same bytes). **This is synthetic data, not Space-Track data**: catalogue numbers are 90000-99999 and every designator is `SYNTH`.

Purpose: run the ounce-core SGP4 suite on inputs that cover the whole model domain and compare the emulator with the same binary running natively on real AArch64 hardware (see the ounce-core `Differential verification` workflow, inputs `sgp4_tle_url` and `sgp4_tle_sha256`).

Strata (equal weights; 92% of each shard): `leo_circ`, `leo_ellip`, `sso_retro`, `eq_polar`, `meo`, `molniya_12h`, `geo_24h`, `deep_other`, `near_decay`. Exception stratum (8%, equal weights over kinds, deliberately invalid or unpropagatable): `nonnumeric`, `ecc_range`, `ecc_high`, `n_zero`, `n_decay`, `cat_mismatch`, `bad_start`, `inc_180`, `singular`. Exact counts per shard: `strata.json`. Parameter ranges: the docstring and code of `gen_tles.py`.

`native_x86_exception_tally.txt` counts the exception messages the SGP4 driver printed when built natively for x86-64 musl and run over all shards (30,769 propagation errors of one kind, 7,974 decayed, and 800 construction errors, among others). It is a description of the inputs, not a result about the emulator.

Do not read the strata weights as a model of real satellites. Any statistical statement made from runs on these files applies to this generator's distribution only. `MANIFEST.txt` lists the sha256 of every file. Results are in `RESULTS.md` once the runs are done.
