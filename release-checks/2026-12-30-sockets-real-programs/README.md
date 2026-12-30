# Real programs talking over sockets inside ounce-core, 30 December 2026

ounce-core `9ca7c9f625b325a52132fd0786cfed521646879d` ([pull request 1762](https://github.com/hffgzktbcc-blip/ounce-core/pull/1762))
adds stream sockets between guest programs: `AF_INET` on loopback and `AF_UNIX` with names, in the emulator's memory,
with no host socket. Before it, `socket` failed with `EAFNOSUPPORT`, so none of these could run.

[run.sh](run.sh) ran each program under Tier-3, the default engine, in an Alpine aarch64 root. [output.log](output.log)
is what they printed, with the versions.

| Program | File | Printed |
|---|---|---|
| Python `ThreadingHTTPServer` and `urllib`, one of the requests to `localhost` | [http_threads.py](http_threads.py) | four replies |
| Python `asyncio`, 20 TCP clients and a Unix socket | [aio.py](aio.py) | every reply |
| Python server, `curl` as a child process (GET, POST, an address outside) | [curl.py](curl.py) | two replies, then `curl` error 7 |
| Node `http` server and client | [http.js](http.js) | five replies |
| `redis-server` and `redis-cli` | [redis.sh](redis.sh) | the values set, and a clean exit |
| `git clone` over HTTP from a Python server | [git-clone.sh](git-clone.sh) | the file and its commit |
| Ruby `TCPServer` with threads | [server.rb](server.rb) | three replies |
| Java `ServerSocket`, compiled by `java` from source | [java.sh](java.sh) | the reply |

[no-network.py](no-network.py) shows what stays refused: a name lookup and `AF_INET6` are `EAFNOSUPPORT`, and a server
nothing connects to stops the run as a deadlock.

[strace.log](strace.log): `strace` on the host saw no network system call while the `curl` case ran, and the same filter
did see those of a native program.

## Limits

- `redis-server` runs only with `--ignore-warnings ARM64-COW-BUG`: without it, it stops at its own kernel self-check,
  which reads `/proc`.
- Each program was run once here. Nothing was timed.
- The behaviour is compared with real Linux call by call in ounce-core's `tests/linux-elf/libc/sockets.c`, not here.
