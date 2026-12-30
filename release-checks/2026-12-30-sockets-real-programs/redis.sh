cd /tmp
redis-server --port 6399 --save "" --appendonly no --daemonize no --ignore-warnings ARM64-COW-BUG >/tmp/redis.log 2>&1 &
i=0
until redis-cli -p 6399 ping >/dev/null 2>&1; do
  i=$((i+1)); [ $i -gt 50 ] && { echo "no answer"; cat /tmp/redis.log; exit 1; }
  sleep 0.2
done
redis-cli -p 6399 set greeting "hello from redis"
redis-cli -p 6399 get greeting
redis-cli -p 6399 incr hits
redis-cli -p 6399 incr hits
printf 'lpush q a b c\nlrange q 0 -1\n' | redis-cli -p 6399
redis-cli -p 6399 shutdown nosave
wait
echo "server exit $?"
