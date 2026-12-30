import socket
try:
    socket.getaddrinfo("example.com", 80)
except OSError as e:
    print("lookup:", e)
try:
    socket.socket(socket.AF_INET6)
except OSError as e:
    print("inet6:", e)
s = socket.socket()
s.bind(("127.0.0.1", 0))
s.listen()
print("waiting", flush=True)
s.accept()
