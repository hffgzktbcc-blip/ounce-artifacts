# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: bee80e4f766e58d80aa6e23a3ea33e757ccb9140
environment: ubuntu-24.04-arm runner; ounce-core v0.13.1 native-jit at the runner commit; differential.yml (runners=linux-arm, engines=interpreter tier3 tier4, opt=O1) (RESULTS.md)
hardware: both
rerun: gh workflow run differential.yml --repo hffgzktbcc-blip/ounce-core --ref bee80e4f766e58d80aa6e23a3ea33e757ccb9140 -f target=<arm-routines|xxhash|testfloat|crate-byteorder> -f runners=linux-arm -f engines="interpreter tier3 tier4" -f opt=O1
