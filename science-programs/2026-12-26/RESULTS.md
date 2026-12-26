# Science programs verification

- Generated: 2026-12-26T09:18:00Z; host: Linux aarch64; reference: **native AArch64 Linux**
- ounce-core commit: eebbe0a4f159ab25f104f46fe3690a81420293a6
- Check: exit 0 and stdout byte-identical to the reference run of the same binaries
- Failed: 0 of 21 comparisons

| Case | Engine | Status | Exit | Bytes | SHA-256 | Reference s | ounce-core s |
|---|---|---|---|---|---|---|---|
| hmmbuild | tier3 | PASS | 0 | 70949 | `8d95e7d0a62016a1` | 0 | 12 |
| hmmsearch | tier3 | PASS | 0 | 57423 | `21bebae100b8b41b` | 0 | 4 |
| hmmscan | tier3 | PASS | 0 | 9660 | `4c5a701f68ee32b4` | 0 | 34 |
| hmmalign | tier3 | PASS | 0 | 16212 | `b1776fa95dd81c2a` | 0 | 2 |
| minimap2 | tier3 | PASS | 0 | 17184 | `5f2d24d56058b721` | 0 | 1 |
| samtools-sort | tier3 | PASS | 0 | 262513 | `608dda6aac8a694e` | 0 | 3 |
| samtools-pileup | tier3 | PASS | 0 | 359792 | `d107c1d3735431f9` | 0 | 63 |
| seqtk | tier3 | PASS | 0 | 7120 | `f19e83570eb5b648` | 0 | 0 |
| bwa | tier3 | PASS | 0 | 21935 | `b0fe7868ed687035` | 0 | 8 |
| bedtools | tier3 | PASS | 0 | 19 | `ac85adab8f2741ce` | 0 | 1 |
| mafft | tier3 | PASS | 0 | 7615 | `beaa31afae43a53a` | 1 | 8 |
| fasttree | tier3 | PASS | 0 | 1801 | `96e33e4bde7f59ed` | 1 | 257 |
| clustalo | tier3 | PASS | 0 | 7570 | `57efdbcef1d87786` | 1 | 18 |
| muscle3 | tier3 | PASS | 0 | 7615 | `7505aa840c326cca` | 0 | 14 |
| phyml | tier3 | PASS | 0 | 196 | `62a4277f9231cd6c` | 1 | 471 |
| primer3 | tier3 | PASS | 0 | 4691 | `d3bf7728e9047b33` | 0 | 4 |
| compression | tier3 | PASS | 0 | 544 | `288bcc17e7ab4cf0` | 0 | 4 |
| sqlite3 | tier3 | PASS | 0 | 103 | `438beb01fd4607ed` | 0 | 0 |
| r-statistics | tier3 | PASS | 0 | 2707 | `c90a33074105809f` | 0 | 23 |
| numpy | tier3 | PASS | 0 | 354 | `612a5cae38c8c745` | 1 | 79 |
| scipy | tier3 | PASS | 0 | 724 | `625f0943307d399f` | 0 | 234 |

## Package versions

```
bedtools 2.31.1+dfsg-2
bwa 0.7.17-7
bzip2 1.0.8-5.1ubuntu0.1
clustalo 1.2.4-8build1
fasttree 2.1.11-2
gzip 1.12-1ubuntu3.2
hmmer 3.4+dfsg-2
libc6 2.39-0ubuntu8.13
mafft 7.505-1
minimap2 2.26+dfsg-1build1
muscle3 3.8.1551-3
phyml 3:3.3.20220408-3build2
primer3 2.6.1-4
python3 3.12.3-0ubuntu2.1
python3-numpy 1:1.26.4+ds-6ubuntu1
python3-scipy 1.11.4-6build1
r-base-core 4.3.3-2build2
samtools 1.19.2-1build2
seqtk 1.4-2
sqlite3 3.45.1-1ubuntu2.12
xz-utils 5.6.1+really5.4.5-1ubuntu0.4
zstd 1.5.5+dfsg2-2ubuntu0.1
```
