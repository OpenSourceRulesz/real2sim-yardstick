#!/usr/bin/env python3
import base64, os, select, socket, sys, urllib.parse
host, port = sys.argv[1], int(sys.argv[2])
proxy = urllib.parse.urlparse(os.environ["https_proxy"])
sock = socket.create_connection((proxy.hostname, proxy.port), timeout=30)
auth=""
if proxy.username:
    creds=f"{urllib.parse.unquote(proxy.username)}:{urllib.parse.unquote(proxy.password or '')}"
    auth="Proxy-Authorization: Basic "+base64.b64encode(creds.encode()).decode()+"\r\n"
sock.sendall(f"CONNECT {host}:{port} HTTP/1.1\r\nHost: {host}:{port}\r\n{auth}\r\n".encode())
buf=b""
while b"\r\n\r\n" not in buf:
    chunk=sock.recv(4096)
    if not chunk: sys.exit("proxy closed")
    buf+=chunk
head,_,rest=buf.partition(b"\r\n\r\n")
if b" 200 " not in head.split(b"\r\n")[0]: sys.exit("CONNECT refused")
out_buf=bytearray(rest)
in_buf=bytearray()
sock.setblocking(False); os.set_blocking(0,False); os.set_blocking(1,False)
stdin_open=True; sock_open=True
while sock_open or out_buf:
    r=[]; w=[]
    if stdin_open and len(in_buf)<1_000_000: r.append(0)
    if sock_open and len(out_buf)<1_000_000: r.append(sock.fileno())
    if in_buf and sock_open: w.append(sock.fileno())
    if out_buf: w.append(1)
    if not r and not w: break
    readable,writable,_=select.select(r,w,[],60)
    for fd in readable:
        try: data=os.read(fd,65536)
        except BlockingIOError: continue
        if not data:
            if fd==0:
                stdin_open=False
                if not in_buf:
                    try: sock.shutdown(socket.SHUT_WR)
                    except OSError: pass
            else: sock_open=False
            continue
        if fd==0: in_buf+=data
        else: out_buf+=data
    for fd in writable:
        try:
            if fd==1:
                n=os.write(1,out_buf); del out_buf[:n]
            else:
                n=sock.send(in_buf); del in_buf[:n]
                if not in_buf and not stdin_open:
                    try: sock.shutdown(socket.SHUT_WR)
                    except OSError: pass
        except BlockingIOError: continue
        except BrokenPipeError: sys.exit(0)
