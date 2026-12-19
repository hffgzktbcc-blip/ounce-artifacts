# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 13ef78f
environment: Ubuntu 24.04 arm64 rootfs ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391 (hawking-rootfs:local); ounce-core native-jit at the runner commit; python 3.12.3, numpy 1.26.4, scipy 1.11.4, rustc 1.98.0 (versions.txt)
hardware: both
rerun: env -i PATH=/usr/bin OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=ARMV8 PYTHONDONTWRITEBYTECODE=1 HOME=/tmp ounce-core run-elf /tmp/hawking-rootfs/usr/bin/python3.12 --cpu=<interpreter|tier3|tier4> --root=/tmp/hawking-rootfs --deterministic --inherit-env --max-insns=1000000000000 -- /work/ounce_twa_small.py > out_<engine>.txt
