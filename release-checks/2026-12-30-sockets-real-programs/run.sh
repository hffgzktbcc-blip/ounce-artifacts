#!/bin/sh
# Runs each program here under ounce-core and prints what it prints.
# usage: run.sh OUNCE ROOT      OUNCE: the ounce-core binary; ROOT: an aarch64 root with these programs
ounce=$1 root=$2
here=$(cd "$(dirname "$0")" && pwd)
run() {
  name=$1
  shift
  echo "=== $name"
  timeout 600 "$ounce" run-elf --max-insns=100000000000 "$root$1" --root="$root" -- "$2" "$3" 2>&1 |
    grep -v -e '^\[run-elf\] engine=' -e 'unimplemented Linux syscall'
}
run "python: threaded HTTP server and urllib" /usr/bin/python3 -c "$(cat "$here/http_threads.py")"
run "python: asyncio over TCP and a Unix socket" /usr/bin/python3 -c "$(cat "$here/aio.py")"
run "python server, curl client" /usr/bin/python3 -c "$(cat "$here/curl.py")"
run "node: http server and client" /usr/bin/node -e "$(cat "$here/http.js")"
run "redis-server and redis-cli" /bin/sh -c "$(cat "$here/redis.sh")"
run "git clone over HTTP from python" /bin/sh -c "$(cat "$here/git-clone.sh")"
run "ruby: TCPServer" /usr/bin/ruby -e "$(cat "$here/server.rb")"
run "java: ServerSocket" /bin/sh -c "$(cat "$here/java.sh")"
run "what stays refused (ends as a deadlock: nothing connects)" /usr/bin/python3 -c "$(cat "$here/no-network.py")"
