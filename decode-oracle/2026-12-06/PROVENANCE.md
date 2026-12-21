# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: a04a8e5029a33e304f00832eabc0777d77b8a127
environment: Apple M3, Darwin 25.6.0 arm64; rustc and cargo 1.98.0; cargo build --release --locked (RESULTS.md)
hardware: hardware
rerun: sh -c 'cd tools/decode-oracle && cargo build --release --locked && cd ../.. && ./tools/decode-oracle/target/release/decode-oracle --sweep --seed 20261206 --count 1000000 --elf tests/linux-elf/bin/*.elf --out decode-oracle-1m-20261206.json'
