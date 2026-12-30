import http.server, threading, urllib.request, socketserver
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = ("you asked for " + self.path).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), H) as s:
    t = threading.Thread(target=s.serve_forever)
    t.start()
    url = "http://127.0.0.1:%d/" % s.server_port
    for name in ("one", "two", "three"):
        print(urllib.request.urlopen(url + name, timeout=10).read().decode())
    print(urllib.request.urlopen("http://localhost:%d/by-name" % s.server_port, timeout=10).read().decode())
    s.shutdown()
    t.join()
print("done")
