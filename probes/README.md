# Raw files moved out of ounce-core

Probe programs, their saved outputs and the speed measurement data that used to sit in
`ounce-core/docs/verify/`. They were copied unchanged on 10 December 2026 from ounce-core
commit `acbc14a`. The write-ups that explain them stay in ounce-core.

| Folder | What is in it | Write-up |
|---|---|---|
| `decode-llvm/` | Decoder against LLVM, two 100,000-word summaries, the Apple M3 chip's answer for the same words, and three load/store words the chip refuses | [README](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/verify/decode-llvm/README.md) |
| `lab-gaps/` | Network and process probe, our output and arm64 Docker output | [README](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/verify/lab-gaps/README.md) |
| `o-tmpfile/` | O_TMPFILE probe and the real chip's output | [README](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/verify/o-tmpfile/README.md) |
| `proc-self-stat/` | /proc/self/stat probe and the real chip's output | [README](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/verify/proc-self-stat/README.md) |
| `perf-hot-paths/` | Speed measurement data, profiles and checks | [RESULTS](https://github.com/hffgzktbcc-blip/ounce-core/blob/main/docs/verify/perf-hot-paths/RESULTS.md) |
