# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: not recorded
check-pin: d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f, 4a9df0bb11028bfd4b0bdf2e4aa36a7a149aef3107ce2379cb0516edf2ba76cb
environment: Apple M3, macOS 26.6.2, Python 3.14.7, numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1, statsmodels 0.15.0; environment freeze pinned in RECEIPT.md
hardware: hardware
rerun: sh -c 'git clone https://github.com/hffgzktbcc-blip/assay && cd assay && git checkout d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f && python3 checks/paper-2605.19850/fetch_data.py && python3 checks/paper-2605.19850/check.py'
