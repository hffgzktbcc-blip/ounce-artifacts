# ounce-core, third hostile round, 25 December 2026 (evening)

**Read at:** main **760a1ae9**, plus the open pull request **#1641** (head 67bf8827). Everything ran on my own x86-64 copy. Nothing went to GitHub, and I started no GitHub runs. The scripts and guests are in `repro-2026-12-25-evening/`.

**Verdict.**
- The memory fix is solid. I tried six ways around it and none worked.
- The half-written store fix on main covers only `STR Q`. Twelve other store forms still leave half their data behind. Open PR #1641 fixes all of them.
- Nothing has changed on the science and quantum findings, or on the native engine's two bugs.

## Today's findings, rechecked

| Finding (report) | Status on 760a1ae9 | Evidence |
|---|---|---|
| Fork memory, 6.8 GB (morning HIGH) | **Fixed** | Same guest stops with status 73 at 3,914 MiB host memory (limit 4 GiB, #1640) |
| Half-written stores (ARM HIGH-1) | **Partly fixed on main; fully fixed in open #1641** | See the table below |
| "Written in safe Rust" (morning MEDIUM-2) | **Fixed** | README now says "Safe Rust core (the optional JIT tier runs generated code)" |
| Litmus suite wording (morning LOW-2) | **Fixed** | v1.3.0 notes now say barriers aren't checked |
| GDB stub has no token (morning LOW-4) | **Documented, not changed** | v1.3.0 notes and LIMITS say "There is no access token" |
| v1.3.0 dated 28 Dec, not tagged (morning LOW-3) | **Unchanged** | Latest tag is still v1.2.0 |
| Native engine wrong on 18 programs, RMIF (ARM MEDIUM-1) | **Not addressed at 760a1ae9; fixed later, see the update at the end** | No commit touched `ounce-nce` at 760a1ae9 |
| Native engine stops self-modifying code (ARM LOW-1) | **Not addressed** | Same |
| Grover/QFT "9/9" with no sources (science Q-HIGH-1) | **Unchanged** | Still in `docs/releases/v0.11.0.md` line 41 and in the GitHub v0.11.0 release text |
| Hawking box and NumPy/OpenBLAS (science) | **Unchanged** | No commits to those files |

### Half-written stores: 31 store forms, each crossing into an unmapped page (`forms.py`)

| Forms | main 760a1ae9 (all three engines) | open #1641 (all three engines) |
|---|---|---|
| `STR Q` (unsigned offset, pre-index, post-index, register), `STUR Q`, `STP Q`, `STNP Q`, `ST1` with one, two or four registers, `STR X`, `STR D`, `STUR W`, `STURH` across the page | nothing written ✓ | nothing written ✓ |
| `STP D` (offset, pre-index, post-index), `STNP D` | **first 8 bytes written** | nothing written ✓ |
| `STP X` (offset, pre-index, post-index), `STNP X` | **first 8 bytes written** | nothing written ✓ |
| `STP W`, `STP W` pre-index, `STP S` | **first 4 bytes written** | nothing written ✓ |
| `ST2`, `ST3`, `ST4` (structure stores; new in this round) | **interleaved bytes written** | nothing written ✓ |

- The base register was unchanged after the fault in every writeback form, on both builds. That's correct.
- **#1641's CI is green on every job that ran.** One job, the published known-answer checks, is skipped on pull requests, as usual.
- **Merging #1641 closes the finding.** It is the one thing in this report that changes results today.

## New attacks on the new code

**Memory cap (#1640): six ways around it, none worked.**

| Attempt | Result |
|---|---|
| 12 forks rewriting 512 MiB each (this morning's guest) | stopped at 3,914 MiB, status 73 |
| Fill the in-memory `/tmp` | refused at 256 MiB (`ENOSPC`) |
| Fill `/dev/shm`, and 16 processes filling both | the 256 MiB is shared by the whole run and by both folders |
| Unread pipe buffers | 64 KiB a pipe, 256 pipes at most, 16 MiB in total |
| Host files under `--root`: 12 processes each opening four 255 MiB files | host memory stayed at 1,027 MiB (1 GiB limit across the run) |
| Queued real-time signals, POSIX timers | not implemented (`ENOSYS`), so nothing to fill |

**Low, new: sleeping processes take turns.** Sixteen processes that each sleep one second take 16 seconds, not one. Without `--deterministic`, one process's real sleep holds up all the others. LIMITS mentions a sleep holding up a thread that waits on it, but not this. A program whose workers poll with short sleeps runs N times slower. The one-hour total sleep limit keeps it bounded.

**Decoder (#1639): agrees with the reference everywhere I looked.**
- *Barrier block:* I checked all 256 barrier and hint words in that block against the reference decoder: 69 both decode, 172 both reject, 0 disagree. 15 are `SB` with a non-zero option, which the reference calls unpredictable and ounce-core rejects.
  - Every reserved DMB and DSB option still runs as a barrier, as the architecture requires.
- *Full opcode walk* (4,194,304 classes), compared with 22 Dec:
  - classes the reference accepts but ounce-core rejects: 328,556, down 2,784;
  - decoded but operands unchecked: 443,275, up 2,784;
  - 0 mismatches, 0 hard failures.
- **Effect:** the new SVE classes moved from "rejected" to "decoded, operands unchecked". They aren't checked against anything yet.

**Random programs against Unicorn (today's main):** 586 programs ran on all three engines, with **0 mismatches**. 14 more didn't assemble because of an old generator flaw on my side.

**Planted bugs in the new code: 4 of 4 caught.**

| Planted bug | Caught by |
|---|---|
| A copied page isn't counted | `guest_bytes_counts_shared_pages_once_and_copies_when_written` |
| The run-wide check made a million times looser | `a_run_over_the_shared_memory_limit_stops_with_the_budget_status` |
| `STR Q` split back into two writes | `a_faulting_16_byte_store_writes_nothing` |
| A forked page-table entry isn't counted | `guest_bytes_counts_shared_pages_once_and_copies_when_written` |

Each was caught by exactly one test. That's enough to catch them, but a second test on the fork path would make the cap harder to break by accident.

**Full test suite on main with `native-jit`:** 1,077 passed, 0 failed, 1 ignored.

## Still open, in order
1. **Merge #1641.** Twelve store forms on main still write half their data before a fault, which a real chip never does.
2. **Native engine:** wrong flags around `RMIF`, 6 wrong branchy programs, and self-modifying code refused. These need an ARM chip to fix and to recheck.
3. **Science and quantum:**
   - commit or strike Grover/QFT "9/9";
   - commit the Cirq and OpenFermion runs;
   - test the Hawking box;
   - make the OpenBLAS comparison like-for-like.
   See the science report's plan.
4. **Small:**
   - the GDB stub still has no token (documented);
   - sleeping processes take turns;
   - v1.3.0 is dated ahead and untagged.

## Not run
- **ARM-only checks:** the native engine and the real-chip store behaviour need an ARM chip, so I couldn't rerun them. Your yes this morning covered the morning's runs only.
- **The test branch:** `audit/arm-2026-12-25` still exists on GitHub. I could reuse it for one more commit with a focused `RMIF` and self-modifying-code test.


## Update after the chip recheck (25 Dec, later)

**What happened after the report above:**
- After I wrote the report above, #1641 (multi-register stores) and #1642 (four native-engine rewriter fixes, including "do not read the rotate amount of RMIF as x18" and "do not read a lane index of INS as x18") were merged.
- With your yes, I pushed one commit to `audit/arm-2026-12-25`. It started one run on GitHub's Linux ARM runner (Neoverse N2, run 51759565928). That run built main at **b729c9a1** and compared it with the chip.
- No other workflow ran for that push.

| Check on the chip | Result on b729c9a1 |
|---|---|
| RMIF with every rotate (0 to 63), 7 masks, 3 starting flags, 3 values: 4,032 cases | **0 differences** on the interpreter, Tier-3, Tier-4 and native |
| This morning's 18 programs that the native engine got wrong | **17 now match the chip.** The 18th (seed 7004101, store-exclusive pairs) gave the chip itself a different result on a repeat, so it can't be judged |
| The same 31 page-crossing store forms | **The chip writes nothing in all 31, and so does every engine.** This includes `ST2`, `ST3` and `ST4`, which this report found earlier |
| Self-modifying code (`smc.S`) | chip, interpreter, Tier-3, Tier-4 print `1226`; **native still stops** ("native rewritten code changed ... reload the guest image") |

**What this changes in the table above:**
- **Half-written stores:** fixed, and confirmed on the chip.
- **Native engine, RMIF:** fixed, and confirmed on the chip.
  - The cause is the one the fix names: the native engine's rewriter read bits 16 to 20 of `RMIF` as a register number. A rotate of 36 or 37 makes those bits read as x18, so the instruction was rewritten wrongly.
  - All 12 wrong-flag programs used `RMIF` with a rotate of 36 or 37, against 13 of 300 programs in general.
- **Native engine, self-modifying code:** **still open.**
- **Still open:**
  - the science and quantum items;
  - the GDB token;
  - serialised sleeps;
  - v1.3.0 dated ahead and untagged.

The branch `audit/arm-2026-12-25` is still on GitHub. I couldn't delete it from here earlier, so it's yours to delete.
