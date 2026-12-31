"""Run real programs under Tier-3 and the new Tier-4 and compare. usage: python3 -I programs.py BINARY ROOT [MAIN]"""
import hashlib
import subprocess
import sys
import time

binary, root = sys.argv[1:3]
main = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
only = sys.argv[4] if len(sys.argv) > 4 else ''
PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
ENV = {'PATH': PATH, 'HOME': '/tmp', 'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'safe.directory',
       'GIT_CONFIG_VALUE_0': '*', 'PYTHONDONTWRITEBYTECODE': '1'}

JAVA = """import java.util.*; import java.util.stream.*; import java.security.MessageDigest;
public class P { public static void main(String[] a) throws Exception {
  var m = new TreeMap<String,Integer>(); var r = new Random(1);
  for (int i = 0; i < 200000; i++) m.merge("k" + r.nextInt(5000), 1, Integer::sum);
  var s = m.entrySet().stream().map(Object::toString).collect(Collectors.joining(","));
  var d = MessageDigest.getInstance("SHA-256").digest(s.getBytes());
  System.out.println(m.size() + " " + HexFormat.of().formatHex(d));
  var t = IntStream.range(0, 4).mapToObj(k -> new Thread(() -> { synchronized (m) { m.merge("t", k, Integer::sum); } }))
      .toList(); t.forEach(Thread::start); for (var x : t) x.join(); System.out.println(m.get("t")); } }
"""
NODE = ("const c=require('crypto'),{Worker}=require('worker_threads');let o=[];for(let i=0;i<40000;i++)"
        "o.push({i,s:String(i*7919%40009)});o.sort((a,b)=>a.s.localeCompare(b.s));const j=JSON.stringify(o);"
        "console.log(c.createHash('sha256').update(j).digest('hex'),JSON.parse(j).length,"
        "(j.match(/\"s\":\"1\\d+\"/g)||[]).length);new Worker('require(\"worker_threads\").parentPort"
        ".postMessage(6*7)',{eval:true}).on('message',m=>console.log('worker',m))")
C = r"""#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <pthread.h>
static unsigned char buf[3 * 4096 + 16];
static long total;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static void *work(void *p) { for (int i = 0; i < 20000; i++) { pthread_mutex_lock(&mu); total += (long)p;
  pthread_mutex_unlock(&mu); } return 0; }
int main(void) {
  unsigned long long h = 14695981039346656037ull;
  for (int pass = 0; pass < 200; pass++)
    for (int off = 4080; off < 4112; off++) {
      unsigned long long v = h ^ (unsigned long long)off; memcpy(buf + off, &v, 8);
      unsigned int w; memcpy(&w, buf + off - 3, 4); unsigned short s; memcpy(&s, buf + off + 5, 2);
      unsigned long long q; memcpy(&q, buf + off - 1, 8);
      h = (h ^ w ^ s ^ q ^ buf[off + 7]) * 1099511628211ull;
    }
  pthread_t t[4]; for (long i = 0; i < 4; i++) pthread_create(&t[i], 0, work, (void *)(i + 1));
  for (int i = 0; i < 4; i++) pthread_join(t[i], 0);
  printf("%llx %ld\n", h, total); return 0; }
"""


def heredoc(path, text):
    return f"cat > {path} <<'END'\n{text}\nEND\n"


JOBS = [
    ('gcc builds and runs C', heredoc('/tmp/p.c', C) + 'cd /tmp && gcc -O2 -pthread p.c -o p && ./p && '
     'gcc -O0 -pthread p.c -o q && ./q'),
    ('make builds Lua, Lua runs', 'mkdir /tmp/l && cp /bench/lua54/*.[ch] /tmp/l && cd /tmp/l && rm -f luac.c onelua.c && '
     'gcc -O1 -DLUA_USE_POSIX -o lua $(ls *.c) -lm && ./lua /bench/words.lua $(find /bench/src/src/linux -name "*.rs" '
     '| sort)'),
    ('javac and java', heredoc('/tmp/P.java', JAVA) + 'cd /tmp && J=/usr/lib/jvm/java-21-openjdk/bin && $J/javac P.java && $J/java P'),
    ('javac hello', heredoc('/tmp/H.java', 'public class H { public static void main(String[] a) { System.out.println("hi"); } }')
     + 'cd /tmp && J=/usr/lib/jvm/java-21-openjdk/bin && $J/javac H.java && $J/java H'),
    ('node with a worker', f'cat > /tmp/n.js <<\'END\'\n{NODE}\nEND\nnode /tmp/n.js'),
    ('python', "python3 -c 'import re,json,hashlib,zlib,threading,queue\n"
     'd=open("/bench/words.lua","rb").read()*500; c=zlib.compress(d,6); print(len(c), zlib.decompress(c)==d)\n'
     'q=queue.Queue(); t=[threading.Thread(target=lambda k=k: q.put(sum(range(k*100000)))) for k in range(4)]\n'
     '[x.start() for x in t]; [x.join() for x in t]; print(sorted(q.get() for _ in t))\n'
     "print(hashlib.sha256(json.dumps(re.findall(rb\"[a-z]+\",d).__len__()).encode()).hexdigest())'"),
    ('ruby', "ruby -e 'require \"digest\"; h=Hash.new(0); 200000.times{|i| h[(i*31%977).to_s]+=1}; "
     "t=4.times.map{|k| Thread.new{(1..100000*k).sum}}; p t.map(&:value); puts Digest::SHA256.hexdigest(h.sort.to_s)'"),
    ('perl', "perl -e 'my %h; $h{$_ % 977} .= \"x\" for 1..300000; "
     "print join(\",\", (sort { $a <=> $b } keys %h)[0..9]), \" \", length(join \"\", values %h), \"\\n\"'"),
    ('sqlite3', "sqlite3 /tmp/d.db \"create table t(a integer, b text); with recursive c(x) as (select 1 union all "
     "select x+1 from c where x<100000) insert into t select x, hex(x*2654435761 % 4294967296) from c; create index "
     "i on t(b); select count(*), sum(a), min(b), max(b) from t; select b from t order by b limit 3;\""),
    ('redis server and client', 'redis-server --port 7399 --save "" --daemonize no --logfile /tmp/r.log & '
     'for i in $(seq 50); do redis-cli -p 7399 ping >/dev/null 2>&1 && break; sleep 0.2; done; '
     'for i in $(seq 20); do redis-cli -p 7399 rpush l $((i*i)) >/dev/null; done; redis-cli -p 7399 lrange l 0 -1; '
     'redis-cli -p 7399 shutdown nosave; wait; echo done'),
    ('git clone and fsck', 'cd /tmp && git clone -q --no-local /bench/ounce.git c && cd c && git fsck --full 2>&1 | '
     'tail -3; git rev-parse HEAD; git ls-files | wc -l'),
    ('go builds and runs', heredoc('/tmp/g.go', 'package main\nimport ("fmt";"sort";"sync")\nfunc main(){var mu '
     'sync.Mutex;var wg sync.WaitGroup;m:=map[int]int{};for k:=0;k<4;k++{wg.Add(1);go func(k int){defer wg.Done();'
     'for i:=0;i<50000;i++{mu.Lock();m[i%977]+=k;mu.Unlock()}}(k)};wg.Wait();keys:=[]int{};for k:=range m{keys=append'
     '(keys,k)};sort.Ints(keys);s:=0;for _,k:=range keys{s=s*31+m[k]};fmt.Println(len(keys),s)}')
     + 'cd /tmp && GOCACHE=/tmp/gc GOFLAGS=-mod=mod go run g.go'),
]

builds = [('tier3', binary, 'tier3'), ('new tier4', binary, 'tier4')] + ([('main tier4', main, 'tier4')] if main else [])
if only == 'lua':
    builds = [('tier3', binary, 'tier3'), ('new tier4', binary, 'tier4')]
bad = 0
JOBS = [j for j in JOBS if (j[0].startswith('make') if only == 'lua' else not j[0].startswith('make'))]
for name, script in JOBS:
    results = {}
    for label, exe, cpu in builds:
        start = time.monotonic()
        try:
            done = subprocess.run([exe, 'run-elf', f'{root}/bin/busybox', f'--root={root}', f'--cpu={cpu}',
                                   '--inherit-env', '--max-insns=1000000000000', '--', 'sh', '-c', script],
                                  env=ENV, capture_output=True, timeout=900 if only != 'lua' else 6000)
            results[label] = (done.returncode, done.stdout, done.stderr, time.monotonic() - start)
        except subprocess.TimeoutExpired:
            results[label] = ('timeout', b'', b'', 900.0)
    same = len({(r[0], r[1]) for r in results.values()}) == 1
    ok = same and results['tier3'][0] == 0 and results['tier3'][1]
    bad += not ok
    times = '  '.join(f'{k} {r[3]:7.2f} s' for k, r in results.items())
    print(f"{'ok  ' if ok else 'BAD '} {name:26} {times}  out {hashlib.sha256(results['tier3'][1]).hexdigest()[:10]}",
          flush=True)
    if not ok:
        for k, r in results.items():
            print(f'     {k}: rc={r[0]} out={r[1][-200:]!r} err={r[2][-300:]!r}', flush=True)
print(f'{len(JOBS) - bad} of {len(JOBS)} agree and succeed')
