# The rerunnability invariant

A receipt is evidence someone else can check. That means a result folder must say
what produced it, in what environment, on what kind of machine, and how to run it
again - or say plainly why it cannot be run again.

Every result folder (the outermost folder with its own `MANIFEST.txt`) carries a
`PROVENANCE.md` with exactly these four fields:

| Field | Value |
| --- | --- |
| `runner-commit` | The exact `ounce-core` commit(s) of the code that produced the evidence, as 7-40 lowercase hex characters, comma separated, or `not recorded`. |
| `environment` | The frozen environment: pinned dependencies, container image digest, lockfile or versions-file reference, or `not recorded`. |
| `hardware` | One of `hardware` (real silicon only), `emulated` (`ounce-core` only), `both` (emulator output compared against real hardware), `unknown`. |
| `rerun` | One exact command that reruns the result, or `not rerunnable, because <real reason>`. |

A receipt is **rerunnable** only when all four are recorded: a runner commit, a
frozen environment, a known hardware target and a rerun command. If any one is
missing, the `rerun` field must say `not rerunnable, because ...` with the reason,
never a command that cannot be tied to a build.

## Rules

- No commit is guessed or backfilled from a date, a branch, a PR number or a
  version tag. If the folder does not name it, the value is `not recorded`.
- A merge or squash commit that only stored a receipt is not a runner commit.
- A command that only rebuilds the inputs is not a rerun command.
- A runner commit must already be named in the folder's other evidence files;
  `PROVENANCE.md` indexes a record, it does not create one.
- `hardware: unknown` and `environment: not recorded` are only allowed on a
  receipt that is explicitly not rerunnable.

`scripts/check_provenance.py` checks all of the above for every result folder,
and `.github/workflows/verify.yml` runs it on every push and pull request. A new
receipt without a valid `PROVENANCE.md` fails CI.

The per-folder `PROVENANCE.md` is covered by the folder's `MANIFEST.txt`, like
every other archived file. `RERUN.md` remains the prose-derived index of what
each folder records; this invariant is the structured record the folder itself
carries.
