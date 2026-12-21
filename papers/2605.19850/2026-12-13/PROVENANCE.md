# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: not recorded
check-pin: d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f, 8b8f71009667595d99bc889a17893c2223f2c3a9c42deaef3d5e45b99fec9b2c
environment: Apple M3, macOS 26.6.2, Python 3.14.7, numpy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, scipy 1.18.1, statsmodels 0.15.0; environment freeze pinned in RECEIPT.md
hardware: hardware
rerun: sh -c 'git clone https://github.com/hffgzktbcc-blip/assay && cd assay && git checkout d4f21b6c7fd56707d70598eb13c5d62a99dfbf1f && python3 checks/paper-2605.19850/fetch_data.py && python3 checks/paper-2605.19850/check.py'
