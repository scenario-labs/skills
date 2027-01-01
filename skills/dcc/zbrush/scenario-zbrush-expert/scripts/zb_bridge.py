#!/usr/bin/env python3
"""ZBrush agent bridge (client side). Sends Python code to a running ZBrush that loaded
zb_plugins/zb_bridge_server.py, prints the JSON reply. Every request carries the session token the
server left in token_path(port).

Usage: python3 zb_bridge.py [--main] [--port 7788] "code"   or   ... -f script.py
In the code, `zbc` is zbrush.commands; assign `result = ...` to return a value.
"""

__version__ = "0.1"  # ZBrush Expert Skills v0.1 (2026-09-24)
import json
import os
import socket
import sys


class TokenError(RuntimeError):
    pass


def token_path(port=7788):
    return os.path.expanduser(f"~/.zb_bridge/token-{port}")


def read_token(port=7788):
    try:
        with open(token_path(port)) as fh:
            return fh.read()
    except FileNotFoundError:
        raise TokenError(f"no session token at {token_path(port)}: the running bridge predates it, "
                         "or runs as another user. Save the work and restart ZBrush with zb_launch.start()") from None


def send(code, mode="thread", port=7788, timeout=600):
    with socket.create_connection(("127.0.0.1", port), timeout=timeout + 5) as s:
        s.sendall((json.dumps({"token": read_token(port), "code": code, "mode": mode, "timeout": timeout}) + "\n").encode())
        data = b""
        while not data.endswith(b"\n"):
            chunk = s.recv(1 << 16)
            if not chunk:
                break
            data += chunk
    reply = json.loads(data.decode())
    if reply.get("refused"):
        raise TokenError(reply["error"])
    return reply


if __name__ == "__main__":
    args = sys.argv[1:]
    mode = "main" if "--main" in args else "thread"
    args = [a for a in args if a != "--main"]
    port = 7788
    if "--port" in args:
        i = args.index("--port"); port = int(args[i + 1]); args = args[:i] + args[i + 2:]
    if args[0] == "-f":
        with open(args[1]) as fh:
            code = fh.read()
    else:
        code = args[0]
    print(json.dumps(send(code, mode, port), indent=1))
