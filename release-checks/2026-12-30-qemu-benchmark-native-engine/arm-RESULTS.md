# ounce-core vs native and qemu-aarch64

- Host: Neoverse-N2 (Linux 7.0.0-1020-azure aarch64)
- Commit: `1ec5622f0b5a0f675d2817a9a1882f56f306f8af` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: every stdout SHA-256 matched the reference. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 2.2 | 272 | 1.00× | 0.20× | — | `9be43696766c` |
| qemu | 10.8 | 8812 | 4.91× | 1.00× | — | `9be43696766c` |
| interpreter | 12.9 | 8356 | 5.86× | 1.19× | — | `9be43696766c` |
| tier3 | 12.2 | 8740 | 5.55× | 1.13× | — | `9be43696766c` |
| tier4 | 49.2 | 16636 | 22.36× | 4.56× | 0 | `9be43696766c` |
| nce | 8.5 | 11748 | 3.86× | 0.79× | — | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 2.6 | 272 | 1.00× | 0.26× | — | `e0c701319fea` |
| qemu | 9.9 | 8872 | 3.81× | 1.00× | — | `e0c701319fea` |
| interpreter | 103 | 8740 | 39.62× | 10.40× | — | `e0c701319fea` |
| tier3 | 67.5 | 8996 | 25.96× | 6.82× | — | `e0c701319fea` |
| tier4 | 123.2 | 17860 | 47.38× | 12.44× | 0 | `e0c701319fea` |
| nce | 8.4 | 12384 | 3.23× | 0.85× | — | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 6.8 | 1432 | 1.00× | 0.06× | — | `4b638a3694b0` |
| qemu | 117.8 | 15304 | 17.32× | 1.00× | — | `4b638a3694b0` |
| interpreter | 1248.1 | 23220 | 183.54× | 10.60× | — | `4b638a3694b0` |
| tier3 | 843.2 | 28172 | 124.00× | 7.16× | — | `4b638a3694b0` |
| tier4 | 2672 | 58348 | 392.94× | 22.68× | 0 | `4b638a3694b0` |
| nce | 27.3 | 26596 | 4.01× | 0.23× | — | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 7 | 440 | 1.00× | 0.09× | — | `5860b58673a9` |
| qemu | 80.9 | 11840 | 11.56× | 1.00× | — | `5860b58673a9` |
| interpreter | 1491 | 12300 | 213.00× | 18.43× | — | `5860b58673a9` |
| tier3 | 1048.6 | 14956 | 149.80× | 12.96× | — | `5860b58673a9` |
| tier4 | 1427.8 | 33992 | 203.97× | 17.65× | 0 | `5860b58673a9` |
| nce | 15.7 | 14820 | 2.24× | 0.19× | — | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 46.5 | 584 | 1.00× | 0.24× | — | `c0099818ea2b` |
| qemu | 191.7 | 9472 | 4.12× | 1.00× | — | `c0099818ea2b` |
| interpreter | 8374.1 | 9124 | 180.09× | 43.68× | — | `c0099818ea2b` |
| tier3 | 5397.6 | 10624 | 116.08× | 28.16× | — | `c0099818ea2b` |
| tier4 | 2640 | 27036 | 56.77× | 13.77× | 0 | `c0099818ea2b` |
| nce | 95.1 | 12988 | 2.05× | 0.50× | — | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 7.1 | 768 | 1.00× | 0.14× | — | `b423301436cf` |
| qemu | 50.6 | 9800 | 7.13× | 1.00× | — | `b423301436cf` |
| interpreter | 1133.2 | 9088 | 159.61× | 22.40× | — | `b423301436cf` |
| tier3 | 703.4 | 10540 | 99.07× | 13.90× | — | `b423301436cf` |
| tier4 | 1588.3 | 25548 | 223.70× | 31.39× | 0 | `b423301436cf` |
| nce | 15.2 | 12260 | 2.14× | 0.30× | — | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 226.8 | 2364 | 1.00× | 0.09× | — | `32d233961e26` |
| qemu | 2467.2 | 16032 | 10.88× | 1.00× | — | `32d233961e26` |
| interpreter | 74830.6 | 28420 | 329.94× | 30.33× | — | `32d233961e26` |
| tier3 | 48096.6 | 34964 | 212.07× | 19.49× | — | `32d233961e26` |
| tier4 | 17093.7 | 68116 | 75.37× | 6.93× | 0 | `32d233961e26` |
| nce | 270.8 | 26340 | 1.19× | 0.11× | — | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 23.9 | 1204 | 1.00× | 0.07× | — | `33536c8f3564` |
| qemu | 326.8 | 13800 | 13.67× | 1.00× | — | `33536c8f3564` |
| interpreter | 6928.8 | 14148 | 289.91× | 21.20× | — | `33536c8f3564` |
| tier3 | 5212.5 | 15596 | 218.10× | 15.95× | — | `33536c8f3564` |
| tier4 | 2344.3 | 28036 | 98.09× | 7.17× | 0 | `33536c8f3564` |
| nce | 110 | 16508 | 4.60× | 0.34× | — | `33536c8f3564` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 87.9 | 272 | 1.00× | 0.29× | — | `475443527521` |
| qemu | 307.9 | 8924 | 3.50× | 1.00× | — | `475443527521` |
| interpreter | 18657.8 | 10604 | 212.26× | 60.60× | — | `475443527521` |
| tier3 | 10258.4 | 11976 | 116.71× | 33.32× | — | `475443527521` |
| tier4 | 4412.7 | 57932 | 50.20× | 14.33× | 0 | `475443527521` |
| nce | 118.5 | 12964 | 1.35× | 0.38× | — | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 3.1 | 272 | 1.00× | 0.16× | — | `2cf6540d03d3` |
| qemu | 19.3 | 8920 | 6.23× | 1.00× | — | `2cf6540d03d3` |
| interpreter | 188.8 | 8356 | 60.90× | 9.78× | — | `2cf6540d03d3` |
| tier3 | 141.4 | 8868 | 45.61× | 7.33× | — | `2cf6540d03d3` |
| tier4 | 708.2 | 34000 | 228.45× | 36.69× | 0 | `2cf6540d03d3` |
| nce | 9.3 | 11748 | 3.00× | 0.48× | — | `2cf6540d03d3` |
