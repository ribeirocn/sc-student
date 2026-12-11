"""L4 — CBC done wrong. Skeleton: fill in the TODOs.

    python3 L4/l4.py          # settings in sc.env (see README.md)
"""

# %% Setup (run this cell first): imports and helpers
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sclient import Oracle  # noqa: E402

BS = 16


def xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def blocks(c: bytes) -> list[bytes]:
    return [c[i : i + BS] for i in range(0, len(c), BS)]


def pkcs7(b: bytes) -> bytes:
    k = BS - len(b) % BS
    return b + bytes([k]) * k


# %% ---------------------------------------------------------------- Task A (in class)


def task_a() -> None:
    o = Oracle.from_env(5401)
    print("\n".join(o.welcome))  # your record format, separator and goal
    # TODO 1: user = filler to reach a block boundary + one sacrificial block +
    #         your goal with the separator and '=' replaced by an allowed byte.
    user = b"TODO"
    raw = bytearray(bytes.fromhex(o.one(f"store {user.hex()}")))  # IV || C1 || C2 || ...
    print(blocks(bytes(raw)))
    # TODO 2: XOR (allowed ^ wanted) into the ciphertext block just BEFORE the
    #         block holding your goal (raw starts with the IV = "C0").
    # print(o.one(f"load {bytes(raw).hex()}"))


# %% ---------------------------------------------------------------- Task B (before the oral)


def task_b() -> None:
    o = Oracle.from_env(5402)
    print("\n".join(o.welcome))  # the secret's format
    sec = bytes.fromhex(o.one("secret"))
    iv_s, c_s = sec[:BS], sec[BS : 2 * BS]
    for _ in range(3):
        r = bytes.fromhex(o.one("encrypt 00"))
        print("IV", r[:BS].hex(), " last block", r[-BS:].hex())
    # TODO 1: find the IV rule (chained or counter) from what you printed.
    # TODO 2: for each guess g: next IV iv_n, m_g = pkcs7(format with g),
    #         p = iv_n ^ iv_s ^ m_g ; encrypt p ; first ciphertext block == c_s ?
    # TODO 3: o.one(f"open {g:03d}") and submit the flag.


# %% Run all tasks (same as: python3 L4/l4.py)
if __name__ == "__main__":
    task_a()
    task_b()
