# Security policy

Please report a security problem privately through GitHub's "Report a vulnerability" option on
this repository's Security tab, not in a public issue. Say which file or folder, what you saw, and
how to reproduce it. You should get an acknowledgement within a week.

This repository holds results for [ounce-core](https://github.com/hffgzktbcc-blip/ounce-core).
In scope here: a file that holds a secret, a file that is not what its folder says it is, a script
that does more than its folder describes, or a `MANIFEST.txt` that `verify.sh` fails to check.
A security problem in the emulator itself belongs in
[ounce-core's security policy](https://github.com/hffgzktbcc-blip/ounce-core/security/policy).

## If you are asked to look at these results

The README section
[Is this safe to open? Check it yourself](README.md#is-this-safe-to-open-check-it-yourself)
says what each kind of file is and gives the commands to rerun `verify.sh`, the secret scan and
the malware scan, and to open the data in a container with no network.

## What the automated scans cover, and what they do not

On every push and pull request, `verify.sh` checks every file against its manifest. On every push
to main and every pull request, gitleaks scans the whole git history for committed secrets, and
ClamAV scans every file for known malware signatures. These find known problems and unlisted changes. They cannot show that a result is
correct, or that a program has no new kind of harmful behaviour. If anything looks wrong to you,
please report it privately as described above, even if you are not sure it is a real problem.
