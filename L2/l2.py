"""L2 — Malleability and LFSRs. Skeleton: fill in the TODOs.

    python3 L2/l2.py          # settings in sc.env (see README.md)

Your group's variant is in o.welcome (printed below) and in o.cmd("info").
"""

# %% Setup (run this cell first): imports and helpers
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sclient import Oracle  # noqa: E402


def xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


# %% ---------------------------------------------------------------- Task A1 (in class)


def task_a1() -> None:
    o = Oracle.from_env(5201)
    print("\n".join(o.welcome))  # your cookie's plaintext and your goal
    raw = bytes.fromhex(o.one("cookie"))
    nonce, ct = raw[:8], raw[8:]      # ct = m XOR keystream(key, nonce)
    m = b"TODO: your cookie plaintext, from the welcome line"
    # TODO: m2 = the plaintext you want (same length as m).
    #       forged = ct XOR m XOR m2 ; keep the SAME nonce (no guessing). Then:
    # print(o.one(f"redeem {(nonce + forged).hex()}"))


# %% ---------------------------------------------------------------- Task A2 (in class)


def task_a2() -> None:
    o = Oracle.from_env(5202)
    print("\n".join(o.welcome))  # your payload format and your target address
    raw = bytes.fromhex(o.one("frame"))
    iv, ct = raw[:3], raw[3:]
    # frame = IV(3) || C,  C = (P || ICV) XOR RC4keystream(IV || k),
    #         ICV = CRC32(P) as 4 bytes little-endian; |P| = len(ct) - 4
    # TODO 1: delta = zeros(|P|) with dst XOR target at the address's offset.
    # TODO 2: the ICV no longer matches. Show that for equal-length a, b:
    #             crc32(a ^ b) == crc32(a) ^ crc32(b) ^ crc32(zeros)
    #         and use it to fix the encrypted ICV without knowing the message text.
    # print(o.one(f"inject {forged.hex()}"))


# %% ---------------------------------------------------------------- Task B (before the oral)


def bits(data: bytes, msb_first: bool) -> list[int]:
    """Bytes to bits, most or least significant bit of each byte first."""
    order = range(7, -1, -1) if msb_first else range(8)
    return [(b >> i) & 1 for b in data for i in order]


def from_bits(bs: list[int], msb_first: bool) -> bytes:
    out = bytearray()
    for i in range(0, len(bs), 8):
        chunk = bs[i : i + 8] if msb_first else bs[i : i + 8][::-1]
        out.append(int("".join(map(str, chunk)), 2))
    return bytes(out)


def berlekamp_massey(s: list[int]) -> tuple[int, list[int]]:
    """TODO: return (L, C) with C[0] = 1 and s[i] = XOR_{j=1..L} C[j]*s[i-j] for i >= L.
    The handout has the pseudocode."""
    raise NotImplementedError


def task_b() -> None:
    o = Oracle.from_env(5203)
    print("\n".join(o.welcome))  # your header
    ct = bytes.fromhex(o.one("ciphertext"))
    header = b"TODO: copy your header here"
    # TODO 1: known keystream = ct XOR header, as bits (MSB first). Run
    #         Berlekamp–Massey ONCE (no tap guessing). If L is about half the
    #         number of bits, the order is wrong: redo it with LSB first.
    # TODO 2: regenerate the whole keystream from the first L bits, decrypt.


# %% Run all tasks (same as: python3 L2/l2.py)
if __name__ == "__main__":
    task_a1()
    task_a2()
    task_b()
