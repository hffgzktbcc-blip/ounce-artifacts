import http.server, threading, subprocess
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Length", "6")
        self.end_headers()
        self.wfile.write(b"hello\n")
    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a):
        pass
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), H) as s:
    t = threading.Thread(target=s.serve_forever)
    t.start()
    url = "http://127.0.0.1:%d/" % s.server_port
    for args in ([url], ["-d", "sent by curl", url]):
        p = subprocess.run(["curl", "-sS", "--max-time", "20", *args], capture_output=True, text=True)
        print(p.returncode, repr(p.stdout), p.stderr.strip())
    # no network: a connection out fails
    p = subprocess.run(["curl", "-sS", "--max-time", "20", "http://192.0.2.1/"], capture_output=True, text=True)
    print(p.returncode, p.stderr.strip())
    s.shutdown()
    t.join()
