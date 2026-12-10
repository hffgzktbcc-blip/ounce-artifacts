# preadv2 / pwritev2: real Linux against ounce-core, 10 December 2026

Question: does ounce-core answer these two calls the same way real Linux does?
Answer: yes for everything these three programs try.

- Real Linux: arm64 Docker on an Apple M3, kernel 7.0.0-43-generic, `/tmp` on tmpfs.
- ounce-core: interpreter, Tier-3 and Tier-4.
- `p.rs`: offsets and flags on a file and a pipe (107 lines). `q.rs`: the same on /dev/null, /dev/urandom,
  eventfd, socketpair and a directory (40 lines). `t.rs`: a read that waits for another thread to write (2 lines).
- All 149 lines are identical on all 3 engines (`linux-*.txt` against `ounce-*.txt`).

Rebuild a probe: `rustc -O --edition 2024 --target aarch64-unknown-linux-musl -C linker=rust-lld p.rs -o p.elf`.
Not tried: files under `--root`, `/proc` files, standard input.
