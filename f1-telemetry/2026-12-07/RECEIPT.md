# Receipt: FastF1 lap and distance harness on a synthetic sample (7 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check, CI run** | **Passed.** Run 47859888781: "PASS c reference equals expected.txt", "PASS c interpreter equals reference", "PASS c tier3 equals reference", "PASS c tier4 equals reference"; FastF1 native equals fastf1_expected.txt, Tier-3 23,404,467,197 instructions (71,316 syscalls), Tier-4 23,404,462,980; failures: 0. |
| **Machine Check, local VM** | **Passed.** local-vm-run.log on the Mac host: "PASS c reference equals expected.txt", "PASS c interpreter equals reference", "PASS FastF1 native equals fastf1_expected.txt", "PASS FastF1 tier3 equals fastf1_expected.txt" and "PASS FastF1 tier4 equals fastf1_expected.txt"; Tier-3 18,729,305,913 instructions (59,799 syscalls), Tier-4 18,729,307,499; failures: 0. The log has no tier3/tier4 C-harness line (could not check). |
| **Science Check** | **Passed as recorded.** "PASS c lap and distance lines equal real FastF1's (12 lines)" in both logs. The telemetry sample is SYNTHETIC, written by make_sample.py, not Formula 1 data (CITATION.txt). |

This checks the harness's lap and distance lines against real FastF1 on a synthetic sample, and the emulator against the native reference; it does not check FastF1 itself. The folder holds the sample CSVs (car, laps, pos), expected.txt, fastf1_expected.txt and the filtered log lines.

## Rerun it

- Date: 2026-12-07 (archive date; the folder records no timezone).
- Runner commit: not recorded (PROVENANCE.md).
- Environment: ubuntu-24.04-arm CI runner and a Mac host; FastF1 3.6.1 on CPython; script scripts/verify/f1_telemetry.sh at 45120da (#931); CI commit 6bb7c055 (main 45120da merged with the sci/dev-stdout stack, #908-#921).
- Not rerunnable: no rerun command is archived; the evidence is filtered CI log lines from run 47859888781 and the local VM log (PROVENANCE.md).

## Limits of this check

- Filtered result lines only; the full CI log was an artifact.
- The sample is synthetic, so it says nothing about real race telemetry beyond FastF1's parsing.
- Two hosts (CI runner and Mac), one run each per engine.
- Not independently reviewed.
