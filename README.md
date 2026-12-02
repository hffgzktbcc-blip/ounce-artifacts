# ounce-artifacts

Data and figures from [ounce-core](https://github.com/hffgzktbcc-blip/ounce-core) work, kept here so the main repository stays small. Each folder has a `MANIFEST.txt` with the sha256 of every file, the commands that made it and the library versions. Nothing here is a release; check the checksums before relying on a file.

| Folder | What it is | Made by |
|---|---|---|
| [`analogue-hawking/2026-12-02/`](analogue-hawking/2026-12-02/) | Raw data, figure and self-test log of a truncated-Wigner analogue Hawking radiation run (2000 trajectories, seed 2026, t=150) and two no-horizon controls. About 76 MB. | `tools/analogue-hawking/hawking_tw.py` at ounce-core commit [`bdb6c97`](https://github.com/hffgzktbcc-blip/ounce-core/commit/bdb6c9760388798ca6eb61f12721da75e09dd08b) |

The run was done twice with the same seed on one machine and gave byte-identical `.npz` files. The `MANIFEST.txt` there names the original development commits; they were squashed into `bdb6c97`, which holds the same script. `MANIFEST.txt` itself has sha256 `f087d9b18a308a9f4167a47de396e97768041b13addc311f3a061d9873a8b1b9`.

Third-party data (for example Space-Track orbital elements) is not stored here unless the folder says so and cites its source.
