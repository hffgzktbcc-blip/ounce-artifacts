# ounce-core: read-only audit and stress test, 25 December 2026

Main at **0d6765de** (25 Dec, 04:37 UTC), 128 commits after the 22 Dec audit (deceb75c). Nothing was changed on GitHub: no pushes, issues, comments or workflow runs. All work was done in local scratch copies. Reproduction files are in `repro-2026-12-25/` beside this report.

**Verdict.** Under attack the execution core held up well:
- about 3,800 random programs agreed with an independent CPU model;
- 2,100 hostile guests did not crash the host;
- no file escaped the sandbox;
- every planted bug was caught.

The real weaknesses are elsewhere:
- a tiny guest can make the host use many gigabytes of memory;
- some 16-byte stores break the emulator's own no-partial-write rule;
- a few public claims say more than the code backs.

## Findings, most serious first

### HIGH-1. A 2 KB guest can make the host use unbounded memory through fork
- **What:** the memory caps are per process (1 GiB of mmap, 512 MiB of brk). Up to 1,024 processes are allowed, and each child's copy-on-write pages are real host memory. Nothing caps the whole process tree.
- **Measured:** `forkmem.S` (repro folder) maps 512 MiB, touches it, forks 12 children, and each child rewrites every page. Under the default settings, apart from a 60M instruction budget so it stops, the host process reached **6,822 MiB** of resident memory in under 4 minutes. The default budget is 2 billion instructions, so the default allows far more.
  - Run: `python3 mon.py 7000 240 ounce-core run-elf forkmem.elf --cpu=tier3 --max-insns=60000000`
- **Ceiling:** the theoretical ceiling is about 1,024 × 1.5 GiB, roughly 1.5 TiB. A laptop will swap or the out-of-memory killer will step in long before that.
- **Why it matters:** SECURITY.md lists "consume unbounded host resources" as in scope. LIMITS.md admits the process caps are counts, "not a memory limit on the whole process". docs/SAFETY.md tells strangers that running a guest is safe without mentioning this.
- **Fix:** a memory budget shared by the whole process tree (for example, count copy-on-write pages as they are copied), or a lower default process cap.

### MEDIUM-1. Three store forms write half their data before faulting; the other five write nothing
- **Test:** a page-crossing 16-byte store at 8 bytes before the end of a mapped page, with the next page unmapped. A SIGSEGV handler then reads the first 8 bytes (`qc3.S`, varied per form). The result was the same on the interpreter, Tier-3 and Tier-4:

| Form | First 8 bytes after the fault |
|---|---|
| `STR Q0, [X22]` (unsigned offset) | **written** |
| `STP D0, D1, [X22]` | **written** |
| `STP X0, X1, [X22]` | **written** |
| `STUR Q0`, `STR Q0` post-index, `STR Q0` register offset, `ST1 {V0.16B}`, `STP Q0, Q1` | not written |

- **Why it's a bug here:**
  - `src/mmu/memory.rs` `write_bytes` says "A faulting cross-page guest store must not modify its accessible prefix".
  - The v1.3.0 changelog says Tier-4's 16-byte stores "check both pages before writing, as the interpreter does".
  - Yet the interpreter's `SimdLoadStoreQ` store (`src/cpu/interpreter.rs` about line 2158) writes two 8-byte halves with separate `write_u64` calls. The pair stores behave the same way.
  - So the same 16 bytes behave differently depending on the addressing form, and the most common Q store breaks the project's own rule.
- **Not checked:** what real hardware does. The Arm architecture may allow a partial write here, so the case is the emulator contradicting itself, not proof that hardware differs.
- **Fix:** route those forms through `check_write` before the first write, and add a cross-page fault test per store form.

### MEDIUM-2. "Written in safe Rust" in the README's second line
- The main crate is `#![forbid(unsafe_code)]`.
- But the release archives are built with `native-jit`: they ship `ounce-recompiler`, with its `unsafe` exec module, and run Cranelift-generated machine code.
- docs/SAFETY.md says this honestly. The README headline doesn't, and it is the line strangers read.
- Suggested wording: "safe Rust core; an optional JIT tier runs generated code".

### LOW-1. Tier-4 compile time can cost far more than it saves
- A hot loop of 4,000 by-element `FMLA` instructions took 6.8 s on Tier-4 against 0.15 s on Tier-3, about 45 times slower.
- 8,000 instructions took 13 s. Growth looks linear, about 1.6 ms per instruction compiled (`bigblock-2000.S` with the count changed).
- Compile time is not charged to the instruction budget, so a guest can burn host CPU outside it.
- LIMITS.md says the lane cap "does not bound compile time", so this is documented. The size of the cost isn't.

### LOW-2. The new litmus suite cannot fail on a barrier bug
- Guest threads run one at a time, so every run is sequentially consistent. The "forbidden outcome = 0" rows (MP+dmb, SB+dmb, LB, IRIW) pass whether or not DMB, acquire or release do anything.
- Only the three counter races (`LDAXR`/`STLXR`, `LDADDAL`, `CASAL`) can actually fail.
- The test file says this honestly. The v1.3.0 release-note headline ("An Armv8-A litmus suite") does not.

### LOW-3. v1.3.0 is announced before it exists
- `Cargo.toml` on main says 1.3.0.
- CHANGELOG and `docs/releases/v1.3.0.md` are dated 28 December 2026, and the notes say "download an archive from this release".
- There is no v1.3.0 tag. Anyone building main gets a binary that calls itself 1.3.0 while the README quick start still points at v1.2.0.

### LOW-4. The GDB stub has no access token
- `run-elf --gdb=PORT` listens on 127.0.0.1 only, which is good, but any local user who connects first gets the session: registers, memory, kill.
- `ounce-core ui` protects the same kind of local port with a random token; `--gdb` doesn't.
- Packet and read sizes are bounded (I checked the code), and writes to read-only code pages are refused. GDB works on the interpreter only, as documented.

### LOW-5. The scheduled nightly fuzz failed two days running
- 23 Dec and 24 Dec: the scheduled run's job was cancelled before any step. On 23 Dec the automatic re-run also failed; on 24 Dec it passed. Issue #1584 is closed.
- Worth watching. Nothing tells you when the scheduled lane keeps failing and only the retry saves it.

### Still open from earlier audits
- v0.11.0 release notes still claim "Grover, QFT: 9/9", and the sources were never committed.
- `verify-release.sh` still counts a `SHA256SUMS` file sitting beside the archive as verified.
- `AGENTS.md` still says commit only as `hffgzktbcc-blip`, but CI accepts two names, and the squash-merge co-author problem stands.
- The committer check in `check_commit_identity.py` is still untested.
- The decoder's full opcode walk (`--encodings`) is still not run in CI.

## What held up (attacks that found nothing)

| Attack | Scale | Result |
|---|---|---|
| Random programs: interpreter, Tier-3, Tier-4 vs **Unicorn 2.1** (QEMU's CPU core, "max" model), comparing all X and V registers, NZCV, FPSR and 2 KB of memory. Profiles: integer, FP scalar and vector (including FZ/DN/rounding modes), loads and stores, LSE atomics, CAS, exclusives, branches, crypto/SM3/SM4/SHA3/SHA512/FHM/RDM/FCMA/FlagM | 3,812 programs, each a loop run 1 to 200 times, so Tier-4 compiled most of them | **0 ounce-core mismatches.** The two raw mismatches were a Unicorn bug: its LSE signed/unsigned max/min do not store. I checked those by hand (ounce-core is right) and then left that family out |
| I8MM `SMMLA`/`UMMLA`/`USMMLA` vs an exact Python model | 360 runs, 1 and 300 iterations | 0 mismatches |
| Corrupted ELF files (header, program-header and section fields, truncation) on all three engines | 1,500 | no host panic, signal or hang |
| System-call storms: random numbers 0-459 with hostile arguments (huge or unaligned pointers, negative values, `-1`, `1<<47`) | 600 guests, 20-120 calls each | no host panic, signal or hang |
| Sandbox escapes with `--root`: `..`, `/../..`, absolute and relative symlinks, a symlinked dir, a symlink to `..`, `/proc/self/root` and `cwd`, scratch symlinks to host paths, write and create under root | 21 paths with `--root`, plus scratch symlinks | nothing outside the root was read; writes under root give `EROFS`; `/proc/self/exe` shows only the guest path |
| Self-modifying code after Tier-4 compiled it (with the cache maintenance Linux requires) | 2 patches | all engines run the new code |
| Fault inside a hot Tier-4 loop: saved pc, x19-x21 and fault address in the signal frame | 1 | identical and exact on all engines |
| Planted one-line bugs in today's new Tier-4 code (atomics max, `EXT` index, `LD1R` high half and post-index step, single-lane count, 16-byte store check width, `FMLS` sign), plus a CPU control | 8 | **all caught** (2 to 8 failing tests each) |
| Full test suite with `--features native-jit` | 1 run | 1,062 passed, 0 failed, 1 ignored |
| README quick start (`hello.elf`) | 1 | prints as claimed: Tier-3, 17 instructions, 2 syscalls, report written |
| HWCAP advertised to guests | 1 | `0x8ae5ffb` / `0x6080`. Every advertised extension I tried decodes (I8MM, BF16, FHM, FlagM2, crypto), and SVE is not advertised |

## Not run, or not checked

- **No real ARM hardware and no QEMU binary here.** The only independent reference was Unicorn 2.1, which is based on an older QEMU and has at least the max/min bug above. Anything hardware-specific stays unchecked, including MEDIUM-1.
- **BF16 results** were not checked for values (Unicorn has no BF16 and the rounding is involved); only decoding was confirmed.
- **Not fuzzed:**
  - SVE, which isn't advertised;
  - multi-threaded races;
  - `--cpu=native`, which needs an ARM Linux host;
  - Windows and macOS hosts.
- GitHub CI was read but not run.
- **One install:** I installed the `unicorn` Python package (2.1) into my scratch environment to have an independent reference. Nothing was installed on your machine.

## How to rerun (from `repro-2026-12-25/`)

```bash
cargo build --release --locked --features native-jit          # in an ounce-core checkout at 0d6765de
clang --target=aarch64-linux-gnu -nostdlib -static -fuse-ld=lld -Wl,-Ttext=0x400000 forkmem.S -o forkmem.elf
python3 mon.py 7000 240 target/release/ounce-core run-elf forkmem.elf --cpu=tier3 --max-insns=60000000
clang ... qc3.S -o qc3.elf && target/release/ounce-core run-elf qc3.elf     # first 8 bytes non-zero = partial write
pip install unicorn==2.1.1; python3 drive.py 1000 1400 mix                   # random differential batch
python3 elffuzz.py 7 1500; python3 scfuzz.py 11 600                          # loader and syscall fuzz
```
