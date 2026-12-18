"""Tiny client for the Communications Security lab oracles.

Your settings go in the file sc.env, next to this file (copy sc.env.example):

    SC_HOST=<lab server, given in class>
    SC_GROUP=G03
    SC_TOKEN=1a2b3c4d
    SC_PORT=5000                     (optional; 5000 is the default)

(Environment variables with the same names, if set, take precedence.)

All labs are served on one port; you choose the lab when you log in. Talk to
a lab's oracle by hand (works everywhere, also on Windows):

    python3 sclient.py L1

Use it from your own scripts:

    from sclient import Oracle
    o = Oracle.from_env("L1")        # connects and logs in to lab L1
    print(o.welcome)                 # what the lab is, with your group's variant
    print(o.task("A1"))              # labs with several tasks (e.g. L2): one task's lines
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
OPTIONAL = ("SC_PORT",)
DEFAULT_PORT = 5000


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
                    if k.strip() in KEYS + OPTIONAL:
                        cfg.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    for k in KEYS + OPTIONAL:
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


def _lab_name(lab) -> str:
    """"L1" as given; also the old per-task port numbers (5101 -> "L1"), so
    scripts written before the labs moved to one port keep working."""
    if isinstance(lab, int) or str(lab).isdigit():
        return f"L{int(lab) // 100 - 50}"
    return str(lab).upper()


class Oracle:
    PROMPT = b"> "

    def __init__(self, host: str, lab: str, group: str, token: str,
                 port: int = DEFAULT_PORT, timeout: float = 30):
        lab = _lab_name(lab)
        try:
            self.conn = _TCP(host, port, timeout)
        except Exception as e:
            raise ConnectionError(
                f"cannot reach the lab server at {host} port {port} ({type(e).__name__}: {e}). "
                f"Check SC_HOST in sc.env."
            ) from None
        self.buf = b""
        self.banner = self._read()
        self.lab = lab
        resp = self.cmd(f"login {self.lab} {group} {token}")
        if not resp or not resp[0].startswith("OK"):
            raise RuntimeError(f"login failed: {' '.join(resp)}")
        # for each task of the lab: a "== ... ==" header, what it is, your
        # group's variant (also: o.cmd("info")); a NOTE line first if you are overdue
        self.welcome = resp[1:]

    def task(self, name: str | None = None) -> list[str]:
        """Your group's variant lines for one task (without its "== ... =="
        header and one-line description). In a lab with one task, just o.task()."""
        blocks, cur = [], None
        for line in self.welcome:
            if line.startswith("== ") and line.endswith(" =="):
                cur = (line, [])
                blocks.append(cur)
            elif cur is not None:
                cur[1].append(line)
        for head, lines in blocks:
            ids = head[len("== Task "):].split(":")[0].split("/") if head.startswith("== Task ") else []
            if (name is None and len(blocks) == 1) or name in ids:
                return lines[1:]
        raise KeyError(f"no task {name!r} in {self.lab}" if name else f"{self.lab} has several tasks: o.task(\"<id>\")")

    @classmethod
    def from_env(cls, lab: str) -> "Oracle":
        """Connect to lab `lab` (e.g. "L1") and log in with the settings from sc.env."""
        cfg = settings()
        missing = [k for k in KEYS if not cfg.get(k)]
        if missing:
            raise KeyError(f"{', '.join(missing)} not set: write them in sc.env (see sc.env.example)")
        return cls(cfg["SC_HOST"], lab, cfg["SC_GROUP"], cfg["SC_TOKEN"],
                   int(cfg.get("SC_PORT") or DEFAULT_PORT))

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


def interactive(lab: str) -> None:
    try:
        o = Oracle.from_env(lab)
    except (ConnectionError, RuntimeError) as e:
        sys.exit(f"error: {e}")
    except KeyError as e:
        sys.exit(f"error: {e.args[0]}")
    print("\n".join(o.banner))
    print(f"(logged in as {settings()['SC_GROUP']} to {o.lab}; type help, or quit to leave)")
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
    if len(sys.argv) != 2 or not (sys.argv[1].upper().startswith("L") or sys.argv[1].isdigit()):
        sys.exit("usage: python3 sclient.py <lab>   e.g. python3 sclient.py L1   (settings in sc.env)")
    interactive(sys.argv[1])
