# 100,000 words: ounce-core, LLVM and the chip

| ounce-core | LLVM | chip | words |
|---|---|---|---:|
| accepts | accepts | runs | 30,979 |
| accepts | accepts | refuses | 1,312 |
| refuses | accepts | refuses | 7,971 |
| refuses | rejects | refuses | 59,738 |

## Chip runs it, ounce-core refuses it (the real gap): 0


## ounce-core accepts it, chip refuses it, not SVE: 230

| LLVM name | words | examples |
|---|---:|---|
| `ldp` | 58 | ad401665 adef5354 acc9bfcf a9cfee5b |
| `mrs` | 37 | d53626e4 d5310bfc d5330da3 d5399868 |
| `sm3ss1` | 28 | ce5013fa ce5b1705 ce5114e9 ce52515f |
| `ldpsw` | 23 | 69ffc571 68fae0c6 69d7a11e 68e12e10 |
| `stp` | 21 | 29bf295a a981ad6f 28b9ca4f a9a71080 |
| `msr` | 19 | d5111483 d51562e2 d51007ae d515b907 |
| `ldnp` | 17 | a87fc471 2c50e83a ac5a8d43 a8696a5a |
| `str` | 5 | f81a2631 f8004e52 f81504a5 b81e2673 |
| `sm3tt1a` | 4 | ce4fa36b ce4fb32b ce49b0fe ce5d83aa |
| `sm3tt2b` | 3 | ce53bc8f ce58be92 ce4f8f0a |
| `sm3tt2a` | 3 | ce55b91e ce528ba1 ce4ab9cf |
| `sm3partw2` | 2 | ce79c4c6 ce6ac638 |
| `strb` | 2 | 380cf421 380d3f7b |
| `ldrh` | 1 | 785e356b |
| `sm4ekey` | 1 | ce70ca2a |
| `ldr` | 1 | b849b631 |
| `ldrsb` | 1 | 38d45ef7 |
| `sm3tt1b` | 1 | ce55940a |
| `ldrsh` | 1 | 788d656b |
| `ldrab` | 1 | f8e44f9c |
| `strh` | 1 | 780a2ed6 |

## ounce-core accepts it, chip refuses it, SVE space (this chip has no SVE): 1,082

| LLVM name | words | examples |
|---|---:|---|
| `cmphi` | 74 | 24a9c9f0 24379c19 24208bd5 24f3889c |
| `cmphs` | 67 | 24d419cb 24201607 24e302e0 248a1ea9 |
| `mov` | 57 | 055e7205 05100d54 05ef2298 05dc20c4 |
| `sel` | 41 | 057cfeaf 0577ca7f 05ecec1d 05fbef11 |
| `st1b` | 40 | e40e47bb e45a481b e4235f45 e42eea56 |
| `ld1b` | 32 | a41e5f2b a4724a1b a46e4a0a a43b51d3 |
| `mla` | 30 | 04d9453b 041f49e1 04d65be2 048c4e35 |
| `mad` | 30 | 0499da95 0411c977 040ecb9f 045fca76 |
| `cmpgt` | 29 | 24d48218 25cb0f3e 24599f17 255e11f9 |
| `ldr` | 28 | 85be096b 85b85550 85a043ef 85bb0763 |
| `msb` | 27 | 0446eaa0 044ef1d2 044ef43f 048fe4c0 |
| `cmpeq` | 26 | 250f98a2 25919ce2 250a86a8 25999cc7 |
| `ld1sb` | 26 | a5af5f5c a58db648 a5cf4327 a5a3beb3 |
| `st1h` | 24 | e4e8fc74 e4c45651 e4c95e2a e4e7ecd5 |
| `mls` | 23 | 04596337 04d568ef 04597c35 04166a4b |
| `cmpne` | 22 | 244fb413 254f93fd 25428019 24d9b8f9 |
| `cmpge` | 22 | 25800d8a 2559030b 24199682 24d78604 |
| `fmad` | 21 | 65e49317 65778339 65fd9ecc 65728619 |
| `fmls` | 20 | 65e82853 65ec3b09 65613da9 65673eb9 |
| `fnmsb` | 19 | 65a0fad0 65fcf343 65b2e8cc 65baf5d3 |
| `fnmad` | 19 | 65e7c0b7 65e7c045 65b4d893 65a5c8dd |
| `fnmla` | 18 | 657b445f 65e44c73 65b552e4 65f64fd2 |
| `fmla` | 18 | 65b00aea 65a20fe6 65f6139a 65f217d7 |
| `ld1h` | 16 | a4c4b5f2 a4ceb303 a4efb5b7 a4c64d45 |
| `fmsb` | 16 | 657ea109 65e0b9e5 6577b79f 65fcb4b8 |
| `ld1sh` | 15 | a50b58d6 a506b575 a5375eda a506b1ef |
| `st1w` | 15 | e57041dc e540fbd7 e540e3b3 e56ae147 |
| `fcmeq` | 15 | 65df694f 65cf7c6b 65d87fcf 658d75ce |
| `fnmls` | 14 | 65b87583 65667042 65e26c1d 65766581 |
| `str` | 14 | e5b91a07 e5995623 e58c4f28 e5924ee0 |
| `ld1w` | 13 | a563ae24 a5464bd7 a54a485c a56aa9fd |
| `ld1d` | 12 | a5eea665 a5e75648 a5e64016 a5e449d7 |
| `st1d` | 11 | e5e2fb2b e5e94b84 e5f14ceb e5ef4da4 |
| `ld1sw` | 10 | a48daa49 a48cbbbb a483475d a48eb602 |
| `fcmge` | 9 | 6582520b 65d158e6 65dc4ccc 65404466 |
| `ssublb` | 8 | 455a118b 455d13fd 45cd116c 459110c9 |
| `trn1` | 6 | 05e75144 05e9728c 05ef733f 05a37188 |
| `index` | 6 | 04b942ec 04724c62 042a4ede 047145e1 |
| `fcmne` | 6 | 654f6678 65cc6413 659d7b73 65cf76bf |
| `fcmgt` | 5 | 654151d5 658f5597 654758f1 65c95e78 |
| `umlslt` | 5 | 44895c91 44cd5ed9 44dd5e86 445e5e10 |
| `fadd` | 5 | 658d0190 65809a96 658701ac 654f00bd |
| `zip1` | 5 | 0569418f 0531617b 056b6160 05e6622b |
| `trn2` | 4 | 05ba772a 056c76af 05ed7456 05ea74b8 |
| `uabalb` | 4 | 45d0cafd 45ddc9d0 45cecbdb 4587ca25 |
| `uzp1` | 4 | 05386aee 05e76abc 05ee48ce 053a6a1d |
| `tbl` | 4 | 05a1331e 053e3084 05ea3285 057231aa |
| `scvtf` | 3 | 6594ad33 65d4aa4f 65d6ac0c |
| `ext` | 3 | 053f016f 052013dc 0533197d |
| `umullb` | 3 | 45c5795a 45cc7887 459f78d6 |
| `nor` | 3 | 258f434c 25814e63 25866b47 |
| `uaba` | 3 | 45d8fc2a 45cbfe2b 454efcc8 |
| `sqdmlalb` | 3 | 448c62d6 448661d3 44586131 |
| `fcvtzu` | 3 | 65d9b8c3 655dbac4 655bb6d1 |
| `usublb` | 3 | 45c41983 45d618a9 459a199b |
| `smlslt` | 3 | 44da55d7 445b57c6 4447550b |
| `and` | 3 | 250d748f 25037dc1 04283372 |
| `saddlt` | 3 | 458505f1 45de05f0 459e0454 |
| `whilels` | 3 | 25340e9c 25eb1eb4 25f41c78 |
| `eors` | 3 | 254d7b21 25416f4a 25455ae1 |
| `smlalb` | 3 | 44d442a9 44c442f3 44404225 |
| `sub` | 3 | 04b307be 047b04bc 048103b9 |
| `fsub` | 3 | 65d7060d 655c0739 65c307b3 |
| `whilelo` | 3 | 25a41d03 257e0c41 25bb0e2f |
| `fmaxnmv` | 2 | 65842083 65442d5a |
| `umlalb` | 2 | 44d74896 44c74a19 |
| `whilelt` | 2 | 25f605a7 25f90503 |
| `addvl` | 2 | 042f5526 042350f3 |
| `ssublt` | 2 | 45501697 45531597 |
| `asr` | 2 | 04809d29 0400828f |
| `saddlb` | 2 | 4545004d 459e01d0 |
| `uzp2` | 2 | 05bd6cb0 05fb6f75 |
| `sabalt` | 2 | 454ec64f 4545c49b |
| `srhadd` | 2 | 445490ba 44548ee3 |
| `bic` | 2 | 250650d7 04e631b5 |
| `uabdlt` | 2 | 45963d46 45513ecf |
| `whilele` | 2 | 253405d9 25b1069a |
| `umlalt` | 2 | 445d4c4d 44494f46 |
| `smlslb` | 2 | 44d95203 4455529a |
| `orrs` | 2 | 25c6540d 25c17c8f |
| `eor` | 2 | 250772c0 04b8326c |
| `uhadd` | 2 | 44d182f5 44d18721 |
| `zip2` | 2 | 05f0652c 052867b9 |
| `sqdmlalt` | 2 | 444f67a3 449e678e |
| `addpl` | 2 | 047c5493 046a5597 |
| `sqdmulh` | 2 | 04ff71f6 04b17127 |
| `umullt` | 2 | 45c87e1b 455c7c48 |
| `sabalb` | 2 | 45c3c0e3 45c1c1bd |
| `add` | 2 | 04c01a0c 04320017 |
| `cntw` | 2 | 04a5e106 04abe373 |
| `nors` | 2 | 25c647a7 25c86685 |
| `ands` | 2 | 254c59ce 254b61e2 |
| `smlalt` | 2 | 444c45fe 44cc479e |
| `inch` | 2 | 0475e25a 047de112 |
| `usublt` | 1 | 45dd1d43 |
| `shsub` | 1 | 449295e5 |
| `umaxv` | 1 | 04492931 |
| `sqabs` | 1 | 4408a402 |
| `smax` | 1 | 04881e49 |
| `mul` | 1 | 04101399 |
| `usqadd` | 1 | 44dd9f65 |
| `umlslb` | 1 | 44d15992 |
| `sminv` | 1 | 040a287d |
| `umax` | 1 | 04091cc7 |
| `uqsubr` | 1 | 44df8535 |
| `bsl1n` | 1 | 046d3c51 |
| `sabdlt` | 1 | 4550372a |
| `uhsubr` | 1 | 44179d3e |
| `eor3` | 1 | 04283823 |
| `saddv` | 1 | 0400356a |
| `sqdmullb` | 1 | 455c6253 |
| `saba` | 1 | 45d0fad7 |
| `uhsub` | 1 | 44d3900c |
| `brkb` | 1 | 25905cef |
| `abs` | 1 | 04d6bc13 |
| `orr` | 1 | 25807169 |
| `neg` | 1 | 0417b170 |
| `fminnmv` | 1 | 6585296a |
| `decb` | 1 | 043de7c8 |
| `ucvtf` | 1 | 6555b3b2 |
| `fmul` | 1 | 654c09f8 |
| `sqrdmulh` | 1 | 042675d3 |
| `uaddlb` | 1 | 458c0ab7 |
| `sqadd` | 1 | 44d89336 |
| `umin` | 1 | 04cb066e |
| `sabdlb` | 1 | 454732a0 |
| `movprfx` | 1 | 04513494 |
| `smaxv` | 1 | 04482ef2 |
| `sqsubr` | 1 | 441e9027 |
| `fmin` | 1 | 658798b7 |
