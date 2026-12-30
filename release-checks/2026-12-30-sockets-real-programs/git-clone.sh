export HOME=/tmp GIT_CONFIG_NOSYSTEM=1
cd /tmp
git init -q -b main src
echo "served over a socket" > src/file.txt
git -C src add file.txt
git -C src -c user.name=a -c user.email=a@b commit -qm first
git clone -q --bare src bare.git
git -C bare.git update-server-info
python3 -m http.server 8137 --bind 127.0.0.1 >/tmp/web.log 2>&1 &
w=$!
i=0
until git clone -q http://127.0.0.1:8137/bare.git copy 2>/tmp/clone.log; do
  i=$((i+1)); [ $i -gt 20 ] && { cat /tmp/clone.log /tmp/web.log; break; }
  sleep 1
done
cat copy/file.txt
git -C copy log --format=%s
kill $w
