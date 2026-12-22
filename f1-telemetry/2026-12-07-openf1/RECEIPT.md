# Receipt: FastF1 lap and distance lines on OpenF1 data (7 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Passed in the CI log.** In run 47867113386: "PASS c interpreter equals reference", "PASS c tier3 equals reference", "PASS c tier4 equals reference"; Tier-3 23,782,894,374 instructions and Tier-4 23,782,889,686, 71,601 syscalls each; "PASS FastF1 tier3 equals native FastF1", "PASS FastF1 tier4 equals native FastF1"; failures: 0. |
| **Science Check** | **Passed as recorded.** "PASS c lap and distance lines equal real FastF1's (18 lines)"; OpenF1 session 9472 gave 2330 car, 2458 position and 6 lap rows; the reference has 6 laps. |

This checks that the C harness and FastF1 produce the same lap and distance lines as real FastF1 on these six laps, and that the emulator matches the native reference; it does not check FastF1 itself. The telemetry is OpenF1 data (CC BY-NC-SA 4.0) and is not stored here; the six requests and their sha256 are listed in fetch_openf1.py in ounce-core (CITATION.txt).

## Rerun it

- Date: 2026-12-07 (archive date; the folder records no timezone).
- Runner commit: not recorded (PROVENANCE.md).
- Environment: ubuntu-24.04-arm CI runner; FastF1 3.6.1 on CPython; the script commit a1f042d (#932) merged with the open sci/dev-stdout stack (#908-#921), commit 9f9e4571 (MANIFEST.txt header).
- Not rerunnable: no rerun command is archived; the evidence is filtered CI log lines from run 47867113386 (PROVENANCE.md).

## Limits of this check

- Filtered result lines only; the full log was a CI artifact.
- One runner, one session, six laps.
- The data is not archived here, so the lines cannot be rechecked without network access to OpenF1.
- Not independently reviewed.
