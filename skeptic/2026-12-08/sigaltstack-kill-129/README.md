# sigaltstack-kill-129

- **Status:** Open (queued for `fix/warroom-kill-proc-sockdgram`)
- **Summary:** `kill(getpid(), SIGUSR1)` returns `-1` (`-ENOSYS`) across `interpreter`, `tier3`, and `tier4` because syscall `129` (`kill`) is in the name table (`src/linux/syscalls.rs:4588`) but missing from dispatch right before `130 => sys_tkill`. Real Apple M3 Linux executes `SIGUSR1` on the alternate stack (`sigaltstack`) and prints `kill=0 sig=10 on_alt=1 pid_match=1`.

## Reproduce
```sh
docker run -i --rm --platform linux/arm64 rust:1-bookworm sh -c 'cat >/x; chmod +x /x; /x' < sigaltstack_restart_torture.elf
ounce-core run-elf sigaltstack_restart_torture.elf --cpu=tier4
```
