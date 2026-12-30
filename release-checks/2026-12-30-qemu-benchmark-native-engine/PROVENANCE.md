# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 1ec5622f0b5a0f675d2817a9a1882f56f306f8af, c5ddb07923f63e2543fe0242875dedb7fd6879a8
environment: GitHub Actions ubuntu-24.04-arm (Neoverse-N2, qemu-aarch64 8.2.2) and ubuntu-latest (x86-64, qemu-aarch64 10.2.1), zig 0.17.1; native-engine tests in an Ubuntu aarch64 virtual machine on an Apple M3, rustc 1.99.0
hardware: both
rerun: sh -c 'git clone https://github.com/hffgzktbcc-blip/ounce-core && cd ounce-core && git checkout 1ec5622f0b5a0f675d2817a9a1882f56f306f8af && python3 -m pip install ziglang==0.17.1 && cargo build --release --locked --features "nce native-jit" && scripts/bench/vs_qemu.sh --out-dir bench-out --runs 3'
