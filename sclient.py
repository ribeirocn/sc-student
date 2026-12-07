"""Tiny client for the Communications Security lab oracles.

Your settings go in the file sc.env, next to this file (copy sc.env.example):

    SC_HOST=<lab server, given in class>
    SC_GROUP=G03
    SC_TOKEN=1a2b3c4d

(Environment variables with the same names, if set, take precedence.)

Talk to an oracle by hand (works everywhere, also on Windows):

    python3 sclient.py 5101

Use it from your own scripts:

    from sclient import Oracle
    o = Oracle.from_env(5101)        # connects and logs in
    print(o.welcome)                 # your group's variant of the task
    lines = o.cmd("ciphertexts")     # list of response lines
    first = o.one("ciphertexts")     # first line, error if the oracle says ERR
    many = o.cmds(["enc 00", "enc 01", "enc 02"])   # one batch: much faster
    print(o.cmd("submit SC{...}"))

"""

from __future__ import annotations

import os
import socket
import sys
from pathlib import Path

KEYS = ("SC_HOST", "SC_GROUP", "SC_TOKEN")


def settings() -> dict:
    """SC_HOST, SC_GROUP, SC_TOKEN: from the environment, else from sc.env
    (next to sclient.py, or in the current folder)."""
    cfg = {}
    for d in (Path(__file__).resolve().parent, Path.cwd()):
        f = d / "sc.env"
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    if k.strip() in KEYS:
                        cfg.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    for k in KEYS:
        if os.environ.get(k):
            cfg[k] = os.environ[k]
    # inside the lab container, "this computer" is the host, not the container
    if os.environ.get("SC_IN_CONTAINER") and cfg.get("SC_HOST") in ("127.0.0.1", "localhost"):
        cfg["SC_HOST"] = "host.docker.internal"
    return cfg


class _TCP:
    def __init__(self, host: str, port: int, timeout: float):
        self.s = socket.create_connection((host, port), timeout=timeout)

    def send(self, data: bytes) -> None:
        self.s.sendall(data)

    def recv(self) -> bytes:
        return self.s.recv(65536)

    def close(self) -> None:
        self.s.close()


class Oracle:
    PROMPT = b"> "

    def __init__(self, host: str, port: int, group: str, token: str, timeout: float = 30):
        try:
            self.conn = _TCP(host, port, timeout)
        except Exception as e:
            raise ConnectionError(
                f"cannot reach the oracle at {host} port {port} ({type(e).__name__}: {e}). "
                f"Check SC_HOST in sc.env and that the lab has started."
            ) from None
        self.buf = b""
        self.banner = self._read()
        resp = self.cmd(f"login {group} {token}")
        if not resp or not resp[0].startswith("OK"):
            raise RuntimeError(f"login failed: {resp}")
        self.welcome = resp[1:]  # your group's variant of the task (also: o.cmd("info"))

    @classmethod
    def from_env(cls, port: int) -> "Oracle":
        """Connect and log in with the settings from sc.env (or SC_* variables)."""
        cfg = settings()
        missing = [k for k in KEYS if not cfg.get(k)]
        if missing:
            raise KeyError(f"{', '.join(missing)} not set: write them in sc.env (see sc.env.example)")
        return cls(cfg["SC_HOST"], port, cfg["SC_GROUP"], cfg["SC_TOKEN"])

    def _prompt_at(self) -> int:
        """Index of the first prompt in the buffer (a '> ' at the start of a line), or -1."""
        if self.buf.startswith(self.PROMPT):
            return 0
        i = self.buf.find(b"\n" + self.PROMPT)
        return i + 1 if i >= 0 else -1

    def _read(self) -> list[str]:
        """One response: everything up to the next prompt."""
        while (i := self._prompt_at()) < 0:
            chunk = self.conn.recv()
            if not chunk:
                i = len(self.buf)
                break
            self.buf += chunk
        data, self.buf = self.buf[:i], self.buf[i + len(self.PROMPT):]
        return [l for l in data.decode(errors="replace").splitlines() if l.strip()]

    def cmd(self, line: str) -> list[str]:
        """Send one command, return the response lines."""
        self.conn.send(line.encode() + b"\n")
        return self._read()

    def cmds(self, lines: list[str]) -> list[list[str]]:
        """Send many commands at once and return their responses, in order.

        Every command is a network round trip; a batch of 256 commands costs
        about one round trip instead of 256."""
        out = []
        for i in range(0, len(lines), 512):
            part = lines[i : i + 512]
            self.conn.send("".join(l + "\n" for l in part).encode())
            out += [self._read() for _ in part]
        return out

    def one(self, line: str) -> str:
        """Send one command that answers with a single line; raise on ERR."""
        resp = self.cmd(line)
        if not resp or resp[0].startswith("ERR"):
            raise RuntimeError(f"{line!r} -> {resp}")
        return resp[0]

    def close(self) -> None:
        try:
            self.conn.send(b"quit\n")
        finally:
            self.conn.close()


def interactive(port: int) -> None:
    try:
        o = Oracle.from_env(port)
    except (ConnectionError, RuntimeError) as e:
        sys.exit(f"error: {e}")
    except KeyError as e:
        sys.exit(f"error: {e.args[0]}")
    print("\n".join(o.banner))
    print(f"(logged in as {settings()['SC_GROUP']}; type help, or quit to leave)")
    print("\n".join(o.welcome))
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not line:
            continue
        if line == "quit":
            break
        print("\n".join(o.cmd(line)))
    o.close()


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit("usage: python3 sclient.py <oracle port>   (settings in sc.env)")
    interactive(int(sys.argv[1]))
