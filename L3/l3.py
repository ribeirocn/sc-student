"""L3 — Why ECB fails. Skeleton: fill in the TODOs.

    python3 L3/l3.py          # settings in sc.env (see README.md)

Your group's variant is in o.welcome (printed below) and in o.cmd("info").
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sclient import Oracle  # noqa: E402


def blocks(c: bytes, n: int) -> list[bytes]:
    return [c[i : i + n] for i in range(0, len(c), n)]


# ---------------------------------------------------------------- Warm-up (local)
# penguin.py (pip install pillow): python3 penguin.py logo.png encrypts the
# pixels of any PNG/JPEG with AES-ECB and AES-CTR. Compare the two images.
# Nothing to submit; keep the images for your notes.

# ---------------------------------------------------------------- Task D (in class)


def task_d() -> None:
    o = Oracle.from_env(5301)
    print("\n".join(o.welcome))  # which other mode your server uses
    other = "TODO"  # the other mode's name, from the welcome line
    for _ in range(20):
        my_plaintext = b"TODO: choose it well"
        c = bytes.fromhex(o.one(f"encrypt {my_plaintext.hex()}"))
        guess = "ecb"  # TODO: decide from c (ecb or the other mode)
        print(o.one(f"guess {guess}"))
    # You just played the IND-CPA game: which plaintext did you choose, and why?


# ---------------------------------------------------------------- Task C (in class)


def task_c() -> None:
    o = Oracle.from_env(5302)

    def enc(p: bytes) -> bytes:
        return bytes.fromhex(o.one(f"enc {p.hex()}"))  # E_k(p || SECRET), ECB mode

    # TODO 1: find the block size bs (feed 1, 2, 3, ... bytes and watch the
    #         length). Which block ciphers have that block size?
    # TODO 2: confirm the mode is ECB.
    # TODO 3: recover SECRET one byte at a time:
    #   - send bs-1 filler bytes: the first block is filler || SECRET[0]
    #   - build a table of enc(filler || g)[:bs] for all 256 values of g
    #     (send the 256 queries in ONE batch: o.cmds([...]); one by one,
    #      the whole secret can take minutes)
    #   - look up the real block in the table; repeat for the next byte
    #     (after the first block, keep shifting the filler and use the last
    #      bs-1 recovered bytes as the prefix)


# ---------------------------------------------------------------- Optional X


def task_x() -> None:
    o = Oracle.from_env(5303)
    print("\n".join(o.welcome))  # your profile format
    # profile <hex email>  -> E_k(profile) in ECB mode (same cipher as task C)
    # signin  <hex profile>
    # TODO: forge a profile with role=admin by cutting and pasting blocks.
    #       Hint: what does a block holding "admin" + PKCS#7 padding look like,
    #       and how long must the email be so that "...role=" ends a block?


if __name__ == "__main__":
    task_d()
    task_c()
    task_x()
