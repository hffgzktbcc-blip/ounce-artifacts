# ounce-core vs native and qemu-aarch64

- Host: AMD EPYC 9V74 80-Core Processor (Linux 7.0.0-1024-azure x86_64)
- Commit: `1ec5622f0b5a0f675d2817a9a1882f56f306f8af` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.4); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: every stdout SHA-256 matched the reference. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 9.7 | 7292 | — | 1.00× | — | `9be43696766c` |
| interpreter | 10.8 | 9304 | — | 1.11× | — | `9be43696766c` |
| tier3 | 10.3 | 9804 | — | 1.06× | — | `9be43696766c` |
| tier4 | 39.2 | 19000 | — | 4.04× | 0 | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 8.6 | 7516 | — | 1.00× | — | `e0c701319fea` |
| interpreter | 73.3 | 9804 | — | 8.52× | — | `e0c701319fea` |
| tier3 | 43.7 | 9968 | — | 5.08× | — | `e0c701319fea` |
| tier4 | 110.5 | 20664 | — | 12.85× | 0 | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 115.2 | 13776 | — | 1.00× | — | `4b638a3694b0` |
| interpreter | 952 | 24292 | — | 8.26× | — | `4b638a3694b0` |
| tier3 | 700 | 28996 | — | 6.08× | — | `4b638a3694b0` |
| tier4 | 2202.4 | 60960 | — | 19.12× | 0 | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 84.7 | 10424 | — | 1.00× | — | `5860b58673a9` |
| interpreter | 995.8 | 13360 | — | 11.76× | — | `5860b58673a9` |
| tier3 | 714.2 | 15972 | — | 8.43× | — | `5860b58673a9` |
| tier4 | 1226.6 | 37648 | — | 14.48× | 0 | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 172.3 | 8128 | — | 1.00× | — | `c0099818ea2b` |
| interpreter | 5691.5 | 10028 | — | 33.03× | — | `c0099818ea2b` |
| tier3 | 3508.7 | 11632 | — | 20.36× | — | `c0099818ea2b` |
| tier4 | 2495.8 | 31380 | — | 14.49× | 0 | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 44.4 | 8284 | — | 1.00× | — | `b423301436cf` |
| interpreter | 936 | 10136 | — | 21.08× | — | `b423301436cf` |
| tier3 | 614.3 | 11480 | — | 13.84× | — | `b423301436cf` |
| tier4 | 1362.1 | 29388 | — | 30.68× | 0 | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 2553.9 | 14780 | — | 1.00× | — | `32d233961e26` |
| interpreter | 51188.6 | 29380 | — | 20.04× | — | `32d233961e26` |
| tier3 | 31234.4 | 35916 | — | 12.23× | — | `32d233961e26` |
| tier4 | 15801.7 | 72132 | — | 6.19× | 0 | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 356.4 | 10720 | — | 1.00× | — | `33536c8f3564` |
| interpreter | 4649.8 | 15120 | — | 13.05× | — | `33536c8f3564` |
| tier3 | 3547 | 16444 | — | 9.95× | — | `33536c8f3564` |
| tier4 | 2230.1 | 31104 | — | 6.26× | 0 | `33536c8f3564` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 304.7 | 7560 | — | 1.00× | — | `475443527521` |
| interpreter | 14749.2 | 11660 | — | 48.41× | — | `475443527521` |
| tier3 | 8091.5 | 13016 | — | 26.56× | — | `475443527521` |
| tier4 | 4437.1 | 61844 | — | 14.56× | 0 | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 16.4 | 7412 | — | 1.00× | — | `2cf6540d03d3` |
| interpreter | 171.6 | 9376 | — | 10.46× | — | `2cf6540d03d3` |
| tier3 | 132.2 | 9884 | — | 8.06× | — | `2cf6540d03d3` |
| tier4 | 595.7 | 36320 | — | 36.32× | 0 | `2cf6540d03d3` |
