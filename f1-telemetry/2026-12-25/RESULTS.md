# F1 telemetry under ounce-core on real race data, 25 December 2026

GitHub Actions run 51759129479 (`verify-f1-telemetry`), ounce-core `b729c9a1960bffec5d86a21588db653b49a812ef`, real Arm Linux runner. The log is `ci-run-51759129479.log`, with one change: the three lines naming the build cache have its hash removed, because a secrets scanner reads it as a key.

Data: 2024 Bahrain Grand Prix race, drivers 1 and 4, laps 2, 4 and 6: 4,487 car samples, 4,487 position samples, 6 lap rows.

| Check | Result |
|---|---|
| C telemetry pipeline, interpreter against the native run | byte-identical |
| C telemetry pipeline, Tier-3 against the native run | byte-identical |
| C telemetry pipeline, Tier-4 against the native run | byte-identical |
| C lap and distance lines against real FastF1's | equal (18 lines) |
| Real CPython and FastF1 3.6.1, Tier-3 against native | byte-identical (24,000,138,319 guest instructions) |
| Real CPython and FastF1 3.6.1, Tier-4 against native | byte-identical (23,991,855,606 guest instructions) |

0 failures. No expected output is stored: each comparison is with a native run in the same job.

This is a correctness check. It gives no speed figure.
