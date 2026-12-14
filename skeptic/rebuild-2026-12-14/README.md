# Test binaries rebuilt without home-folder paths - 2026-12-14

The `.elf` files below had a home-folder path in their debug information. They were rebuilt from
source with Zig 0.17.1 (`zig cc -target aarch64-linux-musl -O2 -static`). No binary was text-edited.

- Entry point and every loaded segment are byte-identical to the old files. Only debug data differs.
- 24 come from the `.c` file beside them.
- 8 (`diff-emu*`) are fuzzer copies of `primes.c` (added here). `mutations.json` records the
  instruction bytes the fuzzer changed; the rebuild script sets them again. The fuzzer's other changed
  bytes were in data that is never loaded, and were not carried over. The truncated file (`-141`) is
  cut at the same place in the debug data.
- Old and new files gave the same exit code and stdout under `ounce-core` on all 3 engines
  (96 of 96 runs, on an Apple M3 Mac, ounce-core release build of 10 Dec).
- Not rerun: the real-chip runs. Recorded outputs elsewhere in `skeptic/` were made with the old
  files and still quote the old SHA-256.
- Git history still holds the old files.

Check, from the repository root:

    python3 scripts/rebuild_skeptic_elfs.py --zig /path/to/zig-aarch64-macos-0.17.1 --check

## Old and new SHA-256

| File | Old | New |
|---|---|---|
| `skeptic/2026-12-08/decoder_sigill_pr966/diff-emu71-chip132-1796729358-293.elf` | `229c61de7f93cf13c6ac9d200e8e23dbb99e4a1dbd3878bbbdfb1b2cf2811a40` | `69323fdf796e4ec2e3b823bda6cd214cce1d8ebb13dcb2ff4ae49d8d37432bc4` |
| `skeptic/2026-12-08/decoder_sigill_pr966/diff-emu71-chip132-1796729652-136.elf` | `cce21dcdec1974026453793cc4bbe934553e03c64ba562e5e7f36c54e87793b6` | `ea7d562baddbcb60ee54235d2ff092029fd49ef1f51d29aedf45c200c46ce12b` |
| `skeptic/2026-12-08/decoder_sigill_pr966/diff-emu71-chip132-1796729653-141.elf` | `b08adfd1c10b7428ec76743631a3d83060c04cd304b10564bfbfbbac5bd57a30` | `e9a62a6eaa3da425a7af2e7cddb3ca1365e39314e849309c43ef93ef8c89aaa9` |
| `skeptic/2026-12-08/decoder_sigill_pr966/diff-emu71-chip132-1796729681-299.elf` | `70f6c0db9cce51d6da944baaa74d73fe6b31ebd206d04be062a9d1b4200887ad` | `babb1f43b67c789d1f00de2e04f999945a5189aa311d0a5799ea772b0602f9a8` |
| `skeptic/2026-12-08/decoder_sigill_wave2/diff-emu71-chip132-1796738764-182.elf` | `25cc592db66e6174506577adaee314ac4f2d7ad1d9f5efa3d71594ff797e0aa9` | `454d9b1826a7718a0902fe8d53c4352be3d427dfae1206d301ca5ace5dbb7cb7` |
| `skeptic/2026-12-08/decoder_sigill_wave2/diff-emu71-chip132-1796738775-244.elf` | `23c251e184eb4bc2d5c762b4d6fb9840e1d737013045b90644091441727b4fc0` | `21cee079898c2889ba838114e4dcc9103bf427168233e81f36d9c5a1a05e96ac` |
| `skeptic/2026-12-08/decoder_sigill_wave2/insn_probe.elf` | `91e0978f871a4783a5d1eb6fb7f11349fdd459b0c232c19839085bb30734e27d` | `170e0789209769e789872cee82332f8c647c13493fc8f8636f88b6d3538cdfbf` |
| `skeptic/2026-12-08/diff-emu0-chip132-281/diff-emu0-chip132-1796742143-281.elf` | `821c03fab93655829c6cc1ca34cf6121f080010efd8e1f601b92ed15b88d8848` | `3a244116695962122272dbb8f41ddc0c52a9b519eb050557d4ef1b92f42ddefb` |
| `skeptic/2026-12-08/diff-emu132-chip139-1703/diff-emu132-chip139-1703.elf` | `6c4004dfaf5ebc739293c5e51c910d4cbd7d9b9618b7e0bf0a3e00ff10cc7337` | `685161fd615e529b291f432e4f3a0bf8e4b31218d661992325371baf5923e9f5` |
| `skeptic/2026-12-08/epoll_eventfd_timerfd_torture/epoll_eventfd_timerfd_torture.elf` | `b6d216d3e4fe89251b30db48f70a556532030b613acfa50e335616bd03244b2b` | `efec4a7b13374f1e78500fc455527c8040c97132ea56424ca6703978a303a7ee` |
| `skeptic/2026-12-08/fcntl_dup_cloexec_signals/fcntl_dup_cloexec_signals.elf` | `05403afc37821ba869636e1d1b58ccd6f3f14f3a8f454421903b1df3bb46af72` | `da50e59b25332304ec7310c8c86faafce090be0ebe0674b05fed36b44e15e878` |
| `skeptic/2026-12-08/file_eof_sigbus/file_eof_sigbus.elf` | `2b2191899fb158a1826d9458db1886354003b3222ec7d4c1bf8ffa35a3d975a5` | `9d09b9a58f86aa6713c33cae15d21e51c308406f41366f26314c94ec375cf813` |
| `skeptic/2026-12-08/file_io_pipes/file_io_pipes.elf` | `91cb83ded1f96b47f7aa1387118cf2a218570fd5d8a68ed6c33b989c01d1102a` | `b100b52fa4f50a15ba91787c1ca02043ae06e06b66bee9c14d02d567bc88e44c` |
| `skeptic/2026-12-08/mem_signal_ucontext/mem_signal_ucontext.elf` | `5a3e2dd260c7c523055693df378211acba2c67ea2035f9f5d6934254cc6a01f1` | `d5152a820ae267f37e088826783a90bc470fa6283a2cc5894bf3ef171ebf1a78` |
| `skeptic/2026-12-08/mprotect-nx-exec/madvise_mincore_brk_torture.elf` | `e97339c4da2be6e30538aa5be19f6d93b6ac8e581b7e2fbd403f8f4f8b0789a2` | `94fa5ab3b56cfea264928f04ff3b46ccc598e4d8a4422b823dcef712cbf6a4a7` |
| `skeptic/2026-12-08/mremap_mprotect_torture/mremap_mprotect_torture.elf` | `71c5467fdfdc3f824d9c2860dcbee795607127200a8a7381a97027c16986907a` | `49f82fbe3db46bfa0e116b50dac43d6bebf34f453488af6738ac018020fcef63` |
| `skeptic/2026-12-08/nx_preadv_eventfd_break/nx_preadv_eventfd_break.elf` | `743d17bdad9b2973b098e2508410d485202306f1d8338ab4823a5ae884d3cdfe` | `d529e1500c815cf6c90fe07cae7686622d34b7c7c164cabc4e79b522e54b0f3f` |
| `skeptic/2026-12-08/openat_efault_break/openat_efault_break.elf` | `6a3efa763d263ba8d703d38272370bf7396882573fe47360ac0ec3110204d950` | `43249c0afaa4c05528293b196d9bdfe9ff0744a437947955ae2a242a3bed3935` |
| `skeptic/2026-12-08/pipe_threads/pipe_threads.elf` | `63ae098bd8fce7b326542f23823d8c38ba3da6506d9d16e2d5e479815accb6b2` | `8f7b27b2ec856f0c092878ba984d6d4df1058b77e92abc121b2da2860a40ba8c` |
| `skeptic/2026-12-08/pr969_torture/pr969_torture.elf` | `e40d008f8c467635a1b0e9b5435400683ed92e24dbb39dac3ea5facd11eb5054` | `a1e97cdbaed61a4135defeb4f2f4612a7809324e9c44d7ad3f3d7a7fba6f77e5` |
| `skeptic/2026-12-08/proc_urandom/proc_urandom.elf` | `38196257cf7ed85d4a5804f6943539939c38e82351e06765756b50a72c923ad9` | `e49ddc66626a33b88aade4b319cf30f4f00b6e9435e9642fe4f781a54979c228` |
| `skeptic/2026-12-08/sigaltstack-kill-129/sigaltstack_restart_torture.elf` | `1ff9470eac00cb6223394fa8cf547434c121c9023ebaf03fe775ada4b305d913` | `ec15fc7e43bcdd8b85480fed8af36ba4f22fde10c88965a1d92687e192e78949` |
| `skeptic/2026-12-08/sigill_trap_catch/sigill_trap_catch.elf` | `3c3e5e83651f8327f4820b314e7a5e8683dd5bdd495a6701171ab9124c55f452` | `f6d0bd836e25a4eada430273ff97d451de96bc7a6241c3647e74685d409a9ae4` |
| `skeptic/2026-12-08/signals_guard/signals_guard.elf` | `b86b5e333284466e11f5c7571d9cd8adc5e9e52e2db6c6b783a17602a396ccbb` | `f913af30fa24faf433c1c10e9e0c73596f99671523dd2930c2bb190e0783aa09` |
| `skeptic/2026-12-08/sock_poll/sock_poll.elf` | `dc193fa1faebb321d895578390197ce6b46591482ac1e2815a5bf0f0c8cf563a` | `e6fa4415eb0df3fac0079cd8913a82426a8be02705e52842dae892ac7792a922` |
| `skeptic/2026-12-09/lseek_seek_data_dev/bigmem_fileio_seek_torture.elf` | `d8ed120a955174e79d45a1f7155c58c46ca2ce0e696e9372c18a740b1811f4d2` | `c40817ab0a40f57a023fb2815649c77e89d4b4c353dcf2297aded66edd8e825e` |
| `skeptic/2026-12-09/lseek_seek_data_dev/seek_data_dev_break.elf` | `ddbc6f1d2a11185b5e6f30c5e0f657ddefd73205d2fdc97586da80c535938930` | `881cc85d204524ef5f106dd4274be4dd49706697f3f3d67236c1525c2bdb5e9f` |
| `skeptic/2026-12-09/sig_ign_pending/sig_ign_pending_break.elf` | `58f1a6cdf1e843ed7bf0e706502641b261a259c820385d8f44c9ce575aab1c24` | `86e40e2eb0d44ed775720dfbcf21928406703176cb5f43cf54a35d65328d8e12` |
| `skeptic/2026-12-09/sig_ign_pending/sig_ign_pending_repro.elf` | `3d9730fe2671af5d89ef4151d0668e78a4b3c990ad38ec311b072d8f16c53e2f` | `b1f4e11e33ca4d4e25e37156bf74fc437c7a69483ef1f356a23f72b959b02ade` |
| `skeptic/2026-12-09/sigaltstack_onstack_break/sigaltstack_onstack_break.elf` | `7054ee298e19cd31e889b622d0820880e1b48e790f50045d9a340ac58b1f3c19` | `6b0963e746f896418a508a21ddd2bfb7c2ec6f49125f6b1600eb02dd7c21b4cc` |
| `skeptic/2026-12-09/timerfd/epoll_eventfd_timerfd_torture.elf` | `b6d216d3e4fe89251b30db48f70a556532030b613acfa50e335616bd03244b2b` | `efec4a7b13374f1e78500fc455527c8040c97132ea56424ca6703978a303a7ee` |
| `skeptic/2026-12-09/timerfd/timerfd_break.elf` | `2f5c5d8fa157b22615536acccec546a5546243d3b52d121749b5b96d10dfd5c7` | `a4872131442b576531e7f06adbd327f3636df750770ed6faeb7d46643168c78b` |
