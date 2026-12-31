#!/bin/sh
# nginx with two worker processes, as in jobs.py. usage: sh nginx-workers.sh OUNCE_BINARY ROOT
# The timeout is only a guard: the run ends when the shell does.
timeout -s KILL 60 "$1" run-elf "$2/bin/busybox" --root="$2" --max-insns=1000000000000 -- sh -c '
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
cat > /tmp/n.conf <<END
daemon off; pid /tmp/n.pid; error_log /tmp/err.log notice; worker_processes 2;
events { worker_connections 64; }
http { access_log /tmp/access.log; client_body_temp_path /tmp/cb; proxy_temp_path /tmp/pt;
  fastcgi_temp_path /tmp/ft; uwsgi_temp_path /tmp/ut; scgi_temp_path /tmp/st;
  server { listen 127.0.0.1:8099; location / { return 200 "hello from nginx\n"; } } }
END
nginx -e /tmp/err.log -c /tmp/n.conf &
sleep 2
curl -s -m 5 http://127.0.0.1:8099/
echo "curl exit $?"
cat /tmp/err.log
' 2>&1
echo "run exit $?"
