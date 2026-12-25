# Tier-4 run time on real programs and real data, Arm, 25 December 2026

GitHub Actions run 51768987139 (`verify-tier4-speed-real.yml`), `ubuntu-24.04-arm`, Neoverse N2, three runs of each, medians:

| Workload | Program | Tier-4 before | Tier-4 now | Less time | Tier-3 now |
|---|---|---|---|---|---|
| webp | `cwebp` (libwebp), six Kodak photographs | 79,175 ms | 76,080 ms | 3.9% | 50,788 ms |
| zstd-c | `zstd` compress, eleven Silesia files | 69,629 ms | 66,099 ms | 5.1% | 126,002 ms |
| zstd-d | `zstd` decompress, the same files | 36,190 ms | 33,293 ms | 8.0% | 36,202 ms |
| simdjson | simdjson over the JSON files it ships | 24,218 ms | 23,301 ms | 3.8% | 32,377 ms |

Every output was identical to the reference run's.

- "Before" is ounce-core `7517e8dec6b53e3ca56c9c37648982aa5d296d86`, before the Tier-4 coverage work.
- "Now" was built from the pull request's test merge `5c28a6e3135f5e2fdf4c0eeda32cd46efd2cdbbe`. Its files equal those of ounce-core `6fc4651919f0bef2f51646529b70715433b10d3a` (#1648), merged as `6d27e216`.
- The Tier-4 work changed run time on these programs by a few percent, not by a large factor.
- On `cwebp`, Tier-4 takes about 1.5 times as long as Tier-3. On the other three it is faster than Tier-3.
- One runner model, one day. The log's three cache-key hashes are replaced by "(hash removed)".
