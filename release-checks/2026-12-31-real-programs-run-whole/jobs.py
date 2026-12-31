"""Run real programs from an Alpine root under ounce-core. usage: python3 -I jobs.py BINARY ROOT CPU [NAME...]"""
import hashlib
import subprocess
import sys
import time

binary, root, cpu, only = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
ENV = {'PATH': PATH, 'HOME': '/tmp'}


def heredoc(path, text):
    return f"cat > {path} <<'END'\n{text}\nEND\n"


CPP = r"""#include <algorithm>
#include <iostream>
#include <map>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
int main() {
  std::map<std::string, int> m; std::mutex mu; std::vector<std::thread> t;
  for (int k = 0; k < 4; k++) t.emplace_back([&, k] { for (int i = 0; i < 20000; i++) {
    std::lock_guard<std::mutex> g(mu); m["k" + std::to_string(i % 977)] += k; } });
  for (auto &x : t) x.join();
  try { m.at("missing"); } catch (const std::out_of_range &) { std::cout << "caught "; }
  long s = 0; for (auto &p : m) s = s * 31 + p.second; std::cout << m.size() << " " << s << "\n";
}"""
NGINX = """daemon off; pid /tmp/n.pid; error_log /tmp/err.log; worker_processes 2;
events { worker_connections 64; }
http { access_log /tmp/access.log; client_body_temp_path /tmp/cb; proxy_temp_path /tmp/pt;
  fastcgi_temp_path /tmp/ft; uwsgi_temp_path /tmp/ut; scgi_temp_path /tmp/st;
  server { listen 127.0.0.1:8099; location / { return 200 "hello from nginx\\n"; }
    location /f/ { alias /tmp/www/; gzip on; gzip_min_length 1; gzip_types text/plain; } } }"""
PHP = """<?php $a = []; for ($i = 0; $i < 200000; $i++) { $k = "k" . ($i * 31 % 977); $a[$k] = ($a[$k] ?? 0) + 1; }
ksort($a); echo count($a), " ", hash("sha256", json_encode($a)), "\\n";
file_put_contents("/tmp/x.txt", str_repeat("abc\\n", 1000)); echo strlen(gzencode(file_get_contents("/tmp/x.txt"))) > 0 ? "gz " : "no ";
echo md5_file("/tmp/x.txt"), "\\n"; echo shell_exec("echo from-shell"); """

JOBS = [
    ('php script', heredoc('/tmp/a.php', PHP) + 'php84 /tmp/a.php'),
    ('php built-in server and curl', 'mkdir -p /tmp/w && echo \'<?php echo "hi ", PHP_MAJOR_VERSION, "\\n";\' > '
     '/tmp/w/index.php; php84 -S 127.0.0.1:8088 -t /tmp/w >/tmp/s.log 2>&1 & for i in $(seq 50); do '
     'curl -sf http://127.0.0.1:8088/ && break; sleep 0.2; done; curl -s http://127.0.0.1:8088/; kill $!; echo done'),
    ('nginx serves files', 'mkdir -p /tmp/www && seq 2000 > /tmp/www/n.txt && ' + heredoc('/tmp/n.conf', NGINX) +
     'nginx -e /tmp/err.log -c /tmp/n.conf & for i in $(seq 100); do curl -sf http://127.0.0.1:8099/ && break; '
     'sleep 0.2; done; curl -s http://127.0.0.1:8099/f/n.txt | sha256sum; curl -s --compressed '
     'http://127.0.0.1:8099/f/n.txt | sha256sum; for i in $(seq 30); do curl -s http://127.0.0.1:8099/ ; done | wc -l; '
     'kill -TERM $(cat /tmp/n.pid); wait; wc -l < /tmp/access.log'),
    ('nginx in one process serves files', 'mkdir -p /tmp/www && seq 2000 > /tmp/www/n.txt && ' +
     heredoc('/tmp/one.conf', NGINX.replace('worker_processes 2;', 'master_process off;')) +
     'nginx -e /tmp/err.log -c /tmp/one.conf & P=$!; for i in $(seq 100); do curl -sf http://127.0.0.1:8099/ && break; '
     'sleep 0.2; done; curl -s http://127.0.0.1:8099/f/n.txt | sha256sum; curl -s --compressed '
     'http://127.0.0.1:8099/f/n.txt | sha256sum; for i in $(seq 30); do curl -s http://127.0.0.1:8099/ ; done | wc -l; '
     'kill -TERM $P; wait; wc -l < /tmp/access.log'),
    ('postgres initdb and queries', 'export PGDATA=/tmp/pg B=/usr/libexec/postgresql17; $B/initdb -U postgres '
     '--no-sync -c shared_buffers=16MB -c max_connections=10 -c max_wal_size=32MB -c min_wal_size=32MB '
     '>/tmp/init.log 2>&1 || { tail -20 /tmp/init.log; exit 1; }; $B/pg_ctl -w -l /tmp/pg.log -o "-k /tmp '
     '-c listen_addresses=\'\'" start >/dev/null || { tail -20 /tmp/pg.log; exit 1; }; $B/psql -h /tmp -U postgres -Atc '
     '"create table t(a int primary key, b text); insert into t select i, md5(i::text) from generate_series(1,50000) i; '
     'select count(*), sum(a), min(b), max(b) from t;"; $B/pg_ctl -m fast stop >/dev/null && echo stopped'),
    ('cmake and ninja build C++', 'mkdir -p /tmp/c && cd /tmp/c && ' + heredoc('main.cpp', CPP) +
     "printf 'cmake_minimum_required(VERSION 3.20)\\nproject(p CXX)\\nfind_package(Threads REQUIRED)\\n"
     "add_executable(p main.cpp)\\ntarget_link_libraries(p Threads::Threads)\\n' > CMakeLists.txt && "
     'cmake -S . -B b -G Ninja -DCMAKE_BUILD_TYPE=Release >/tmp/cm.log 2>&1 || { tail -20 /tmp/cm.log; exit 1; }; '
     'ninja -C b >/tmp/nj.log 2>&1 || { tail -20 /tmp/nj.log; exit 1; }; ./b/p'),
    ('ffmpeg makes and reads video', 'cd /tmp && ffmpeg -hide_banner -v error -f lavfi -i testsrc2=size=320x240:rate=25 '
     '-f lavfi -i sine=frequency=440:sample_rate=44100 -t 3 -c:v mpeg4 -q:v 5 -c:a aac -b:a 64k -bitexact -threads 4 '
     'v.mp4 && ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of csv=p=0 v.mp4 && ffmpeg '
     '-hide_banner -v error -i v.mp4 -map 0:v -f framemd5 - | sha256sum'),
    ('curl, file and checksum tools on local files', 'cd /tmp && seq 100000 > a && file -b a /bin/busybox | cut -c1-60; '
     'sha256sum a; curl -s file:///tmp/a | sha512sum | cut -c1-40; sort -n --parallel=4 -r a | head -3; '
     'ls --color=never -l a | busybox awk \'{print $5}\'; timeout 5 sleep 1 && echo slept'),
]

bad = 0
for name, script in JOBS:
    if only and not any(o in name for o in only):
        continue
    start = time.monotonic()
    try:
        done = subprocess.run([binary, 'run-elf', f'{root}/bin/busybox', f'--root={root}', f'--cpu={cpu}',
                               '--max-insns=1000000000000', '--', 'sh', '-c', script],
                              env=ENV, capture_output=True, timeout=900)
        code, out, err = done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired as e:
        code, out, err = 'timeout', e.stdout or b'', e.stderr or b''
    print(f'== {name}: rc={code} {time.monotonic() - start:.1f} s')
    print(out.decode(errors='replace')[-900:])
    if err:
        print('  stderr:', err.decode(errors='replace')[-1200:])
    sys.stdout.flush()
