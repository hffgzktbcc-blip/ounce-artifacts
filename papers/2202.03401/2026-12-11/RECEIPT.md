# Receipt: Ivshina & Winn (2022) ephemerides vs newer published fits (11 Dec 2026)

| Box | Result |
| --- | --- |
| **Machine Check** | **Could not check, not applicable.** No ounce-core run is recorded: this is a hand-run Python cross-check with the standard library (csv, math, re). |
| **Science Check, composite** | **Partly reproduced.** 342 of 382 planets matched by name; 324 agree within 3 sigma, 18 disagree. Two independent models (SubQ Savant and Muse Ember) redid it with their own code: 343 matched / 326 agree / 17 disagree, with an identical worst-10 list; the small difference is name matching. |
| **Science Check, raw observations** | **Counts reproduced.** An independent implementation of the receipt's criterion (nearest cycle of the claimed P and T0, dof = N-2, match when chi2 <= dof + 3*sqrt(2*dof)) on the paper's own measured times reproduces the receipt's counts exactly: 218 match, 102 do not match within reported errors, 61 could not check (fewer than 3 times), 1 no observation. |
| **Science Check, per-reference** | **Mostly explains the pulls.** The worst planets' large pulls come from single outlier archive rows (mostly ExoFOP compilation entries), not a coherent body of newer observations: WASP-12 b 12 refs, median 116 s, largest 665 s; CoRoT-11 b 5 refs, median 406 s, largest 6,890 s; WASP-89 b 5 refs, 68 s, 770 s; HD 189733 b 11 refs, 42 s, 970 s; WASP-108 b 1 ref, 53 s; KELT-24 b 8 refs, 33 s, 100 s; HAT-P-69 b 5 refs, 40 s, 424 s; HAT-P-16 b 10 refs, 37 s, 91 s; WASP-20 b 6 refs, 13 s, 66 s; HATS-15 b 2 refs, 702 s. Exceptions: XO-3 b - 11 of 12 refs agree within about 70 s, one row (Rusznak et al. 2025) is +53,462 s off and is the row behind the composite; WASP-161 b - the composite is a 2019 pre-paper ephemeris and the 2022-05 Patel & Espinoza row agrees within 14 s; HAT-P-16 b and WASP-20 b - the composite differs by about 800 s but no individual row we fetched shows it, provenance unresolved. |

This compares fitted ephemerides, not raw observations: a newer fit includes newer data, so a mismatch says the 2022 claim did not hold against later fits, not that a planet is wrong. `pl_pubdate` is blank for every row of the composite snapshot, so entries could not be filtered to "published after the paper" (README.md).

## Rerun it

- Date: 2026-12-11 (archive date; the folder records no timezone).
- Runner commit: not recorded (PROVENANCE.md).
- Environment: Python 3 standard library (csv, math, re) with the scripts in scripts/; the exact Python version and host are not recorded.
- Not rerunnable: no runner commit or single rerun command is recorded for the hand-run cross-check; README.md has the two commands, which need data/table3.csv and data/pscomppars-2026-12-11.csv in the working directory.
- Pinned inputs: paper PDF sha256 `c07047683b2edb7b431b2b54f487519f43660cb2329fa624254f3b531bf68fc7`; Zenodo tt-master.zip `e61dd108cd8138c004d6b1dc998a694e05e915bf9828b6e7c315b7aefadd6453`; data/table3.csv `368335b7355a007088a7853badcdb324a925408596b2ae3c2d90c847f1732fa4`; data/pscomppars-2026-12-11.csv taken 2026-12-11 via TAP (no hash pinned in README.md).

## Limits of this check

- Fitted ephemerides, not raw transit times.
- Different papers use different T0 epochs and time definitions; cycle alignment handles epochs, not definition changes.
- TTVs, underestimated errors or systematics can inflate pulls after many cycles.
- No check of the paper's period-change claims beyond a quadratic correction: it reduced WASP-161's pull from 45 to 18 sigma but made WASP-12's and CoRoT-2's worse.
- The independent redo (343 matched / 326 agree / 17 disagree) has no archived output in the folder; could not check it here.
- One hand run; not independently reviewed.
