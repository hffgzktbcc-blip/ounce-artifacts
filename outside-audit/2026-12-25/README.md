# Outside audit, 25 December 2026

Three reports by a separate AI auditor (Claude), run at the owner's request against ounce-core, and a fourth audit the owner sent the same day, all kept as received. Two edits: the owner's name is written as "the owner" (report 2), and one local time is written in UTC (report 1).

The findings are the auditor's. Filing them here did not re-run them.

| File | Read | Where it ran |
|---|---|---|
| `report-1.md` | ounce-core `0d6765def6e0f019836839fa62c1a2bf5f34c116` | the auditor's x86-64 copy |
| `report-2.md` | ounce-core `bdc3e252ebb7e61e54f686d912f31c6b2e9abf50` | GitHub Arm Linux runners (real chips); log `chip-run-51744422863.log` |
| `report-3.md` | ounce-core `760a1ae95fe228284e886daab50eb1c833e92728`, then ounce-core `b729c9a1960bffec5d86a21588db653b49a812ef` on the chip | x86-64, then a Neoverse N2 runner; log `chip-run-51759565928.log` |
| `report-4.md` | ounce-core `aaaaf0c4b1dc2b5d797e514fc4163d762e065666` | an x86-64 host; job logs read through the GitHub API (no log stored here) |

The programs the reports call `repro-2026-12-25*` are not stored here. The chip checks' scripts are in `audit-arm/` on ounce-core branch `audit/arm-2026-12-25`.

## Where the findings stood when filed

Fixed:
- a forking guest could make the host use 6.8 GB ([#1640](https://github.com/hffgzktbcc-blip/ounce-core/pull/1640));
- multi-register stores wrote half their data before a fault ([#1641](https://github.com/hffgzktbcc-blip/ounce-core/pull/1641));
- the native engine misread `RMIF` and `INS` encodings ([#1642](https://github.com/hffgzktbcc-blip/ounce-core/pull/1642)).

Open:
- the native engine stops self-modifying code (being written into `docs/LIMITS.md`, [#1645](https://github.com/hffgzktbcc-blip/ounce-core/pull/1645));
- the GDB stub has no access token (documented);
- sleeping processes take turns instead of sleeping together;
- the v0.11.0 "Grover, QFT: 9/9" line has no committed source, and the report's other science points;
- v1.3.0 is dated before its tag exists.

From `report-4.md` (which big programs were really run), open when filed:
- the six items under "What I'd fix first".
