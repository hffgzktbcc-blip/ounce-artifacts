# SVE programs

Reference: this AArch64 machine, natively. ounce-core commit: 85419f80c42025097c8dda11740e5c29370e8aae.
Reference CPU part 0xd49, vector length 128 bits.

Inputs, sha256:

    fe64b1ed12bf1c6b3fee2aa6ad1d77e57515b9771cdbc98cd97bf59272870dff  program.bin
    3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986  text.txt
    5285074b993d4abe29818a4cea2cfcf677a963da4bc983a387da309b0cc896e3  zones.tab

| case | bits | result | status | bytes | sha256 |
| --- | --- | --- | --- | --- | --- |
| lz4-compress | 128 | PASS | 0 | 3305525 | `27fca717296a260d` |
| lz4-compress | 256 | PASS | 0 | 3305525 | `27fca717296a260d` |
| lz4-decompress | 128 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| lz4-decompress | 256 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| zstd-compress | 128 | PASS | 0 | 2823552 | `7c2300fce2ac7494` |
| zstd-compress | 256 | PASS | 0 | 2823552 | `7c2300fce2ac7494` |
| zstd-decompress | 128 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| zstd-decompress | 256 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| zstd-level-19 | 128 | PASS | 0 | 11555 | `c071327ef3e48438` |
| zstd-level-19 | 256 | PASS | 0 | 11555 | `c071327ef3e48438` |
| gzip-compress | 128 | PASS | 0 | 2701534 | `8883553deab37a4e` |
| gzip-compress | 256 | PASS | 0 | 2701534 | `8883553deab37a4e` |
| gzip-decompress | 128 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| gzip-decompress | 256 | PASS | 0 | 7845064 | `fe64b1ed12bf1c6b` |
| xxhsum-H0 | 128 | PASS | 0 | 16 | `299e3d0885b5a67e` |
| xxhsum-H0 | 256 | PASS | 0 | 16 | `299e3d0885b5a67e` |
| xxhsum-H1 | 128 | PASS | 0 | 24 | `12f9aad58bc984d1` |
| xxhsum-H1 | 256 | PASS | 0 | 24 | `12f9aad58bc984d1` |
| xxhsum-H2 | 128 | PASS | 0 | 40 | `f365ccc51de136d6` |
| xxhsum-H2 | 256 | PASS | 0 | 40 | `f365ccc51de136d6` |
| xxhsum-H3 | 128 | PASS | 0 | 29 | `97ef02e36ca768e0` |
| xxhsum-H3 | 256 | PASS | 0 | 29 | `97ef02e36ca768e0` |
| sqlite-queries | 128 | PASS | 0 | 9827 | `0d3b8cfe768bbd4c` |
| sqlite-queries | 256 | PASS | 0 | 9827 | `0d3b8cfe768bbd4c` |
| lua-math | 128 | PASS | 0 | 168 | `0f61d5a0a48f7553` |
| lua-math | 256 | PASS | 0 | 168 | `0f61d5a0a48f7553` |
| lua-sort | 128 | PASS | 0 | 77 | `512460766c5312dd` |
| lua-sort | 256 | PASS | 0 | 77 | `512460766c5312dd` |
| lua-strings | 128 | PASS | 0 | 119 | `e3f98e0616c607d0` |
| lua-strings | 256 | PASS | 0 | 119 | `e3f98e0616c607d0` |
| lua-utf8 | 128 | PASS | 0 | 25 | `947c8cf18506faa6` |
| lua-utf8 | 256 | PASS | 0 | 25 | `947c8cf18506faa6` |
| lua-bitwise | 128 | PASS | 0 | 60 | `3fb6a756c867d307` |
| lua-bitwise | 256 | PASS | 0 | 60 | `3fb6a756c867d307` |
| lua-tpack | 128 | PASS | 0 | 264 | `dd3323a8379fc02e` |
| lua-tpack | 256 | PASS | 0 | 264 | `dd3323a8379fc02e` |

0 of 36 comparisons failed.
