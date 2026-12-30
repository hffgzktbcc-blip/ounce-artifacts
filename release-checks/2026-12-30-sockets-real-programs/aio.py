import asyncio
async def serve(r, w):
    while data := await r.readline():
        w.write(data.upper())
        await w.drain()
    w.close()
async def client(port, i):
    r, w = await asyncio.open_connection("127.0.0.1", port)
    w.write(b"client %d\n" % i)
    line = await r.readline()
    w.close()
    await w.wait_closed()
    return line.decode().strip()
async def main():
    s = await asyncio.start_server(serve, "127.0.0.1", 0)
    port = s.sockets[0].getsockname()[1]
    print(await asyncio.gather(*(client(port, i) for i in range(20))))
    u = await asyncio.start_unix_server(serve, "/tmp/aio.sock")
    r, w = await asyncio.open_unix_connection("/tmp/aio.sock")
    w.write(b"over a unix socket\n")
    print((await r.readline()).decode().strip())
    w.close()
    u.close()
    s.close()
asyncio.run(main())
