# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: not recorded
check-pin: 03846888b3b3a3baa18cef1fffc97665416a5b5f, 256dc8de08b9965521319bddef7b2a44b0f6a61bfdb800cf00ea2efd8b8a55d0
environment: Apple M3, macOS 26.6.2, Python 3.14.7, numpy 2.5.5, scipy 1.18.1; environment freeze pinned in RECEIPT.md
hardware: hardware
rerun: sh -c 'git clone https://github.com/hffgzktbcc-blip/assay && cd assay && git checkout 03846888b3b3a3baa18cef1fffc97665416a5b5f && python3 checks/paper-2610.19328/fetch_repo.py && python3 checks/paper-2610.19328/check.py'
