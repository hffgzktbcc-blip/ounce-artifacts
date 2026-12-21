# The rerunnability invariant

A receipt is evidence someone else can check. That means a result folder must say
what produced it, in what environment, on what kind of machine, and how to run it
again - or say plainly why it cannot be run again.

Every result folder (the outermost folder with its own `MANIFEST.txt`) carries a
`PROVENANCE.md` with these four required fields, plus an optional `check-pin`
field for native or Assay checks that do not use `ounce-core`:

| Field | Value |
| --- | --- |
| `runner-commit` | The exact `ounce-core` commit(s) of the code that produced the evidence, as 7-40 lowercase hex characters, comma separated, or `not recorded`. |
| `check-pin` | Optional (native/Assay checks only). The exact check script commit (7-40 lowercase hex) and/or `check.py` SHA-256 (64 lowercase hex), comma separated, when `runner-commit` is `not recorded`. |
| `environment` | The frozen environment: pinned dependencies, container image digest, lockfile or versions-file reference, or `not recorded`. |
| `hardware` | One of `hardware` (real silicon only), `emulated` (`ounce-core` only), `both` (emulator output compared against real hardware), `unknown`. |
| `rerun` | One exact command that reruns the result, or `not rerunnable, because <real reason>`. |

A receipt is **rerunnable** when all of these are recorded:
- an `ounce-core` `runner-commit` **or** (for a native/Assay check with `hardware: hardware` and `runner-commit: not recorded`) a `check-pin`,
- a frozen `environment`,
- a known `hardware` target, and
- an exact `rerun` command.

If any required piece is missing, the `rerun` field must say `not rerunnable, because ...`
with the reason, never a command that cannot be tied to a build or pinned check code.

## Rules

- No commit or hash is guessed or backfilled from a date, a branch, a PR number
  or a version tag. If the folder does not name it, the value is `not recorded`.
- A merge or squash commit that only stored a receipt is not a runner commit.
- A command that only rebuilds the inputs is not a rerun command.
- Every `runner-commit` and `check-pin` must already be named in the folder's
  other evidence files; `PROVENANCE.md` indexes a record, it does not create one.
- When `check.py` is in the folder, `check-pin` must match the real SHA-256 of
  `check.py` on disk. When `check-pin` pins an Assay check (no `check.py` in the
  folder), it must include the backed Assay commit (7-40 hex).
- `check-pin` without `runner-commit` is only valid when `hardware: hardware`
  (native/Assay checks that never execute inside `ounce-core`).
- `hardware: unknown` and `environment: not recorded` are only allowed on a
  receipt that is explicitly not rerunnable.

`scripts/check_provenance.py` checks all of the above for every result folder,
and `.github/workflows/verify.yml` runs it on every push and pull request. A new
receipt without a valid `PROVENANCE.md` fails CI.

The per-folder `PROVENANCE.md` is covered by the folder's `MANIFEST.txt`, like
every other archived file. `RERUN.md` remains the prose-derived index of what
each folder records; this invariant is the structured record the folder itself
carries.
