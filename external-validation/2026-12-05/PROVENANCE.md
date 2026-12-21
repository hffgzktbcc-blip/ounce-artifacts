# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: bee80e4f766e58d80aa6e23a3ea33e757ccb9140
environment: ubuntu-24.04-arm runner; ounce-core v0.13.1 native-jit at the runner commit; differential.yml (runners=linux-arm, engines=interpreter tier3 tier4, opt=O1) (RESULTS.md)
hardware: both
rerun: not rerunnable, because no single local rerun command is recorded and gh workflow run --ref cannot target an untagged past commit (the evidence is four differential.yml CI run logs: 47487206207, 47487209838, 47487212877, 47487215655)
