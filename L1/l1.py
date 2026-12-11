"""L1 — Stream ciphers done wrong. Skeleton: fill in the TODOs.

    python3 L1/l1.py          # settings in sc.env (see README.md)
"""

# %% Setup (run this cell first): imports and helpers
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sclient import Oracle  # noqa: E402


def xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


# %% ---------------------------------------------------------------- Task A


def task_a() -> None:
    o = Oracle.from_env(5101)
    cts = [bytes.fromhex(line) for line in o.cmd("ciphertexts")]
    print(f"{len(cts)} ciphertexts, lengths {[len(c) for c in cts]}")

    key = bytearray(max(map(len, cts)))  # your guess of the keystream, byte by byte

    # TODO 1: XOR two ciphertexts. What do you get, and why is the key gone?
    # TODO 2: the space trick (handout, step 2). For each sentence i and column j:
    #         if c_i[j] ^ c_k[j] is a letter for most other k, m_i[j] is probably
    #         a space and key[j] = c_i[j] ^ 0x20.
    # TODO 3: it is a vote (step 3): punctuation and digits fool the test, so per
    #         column keep the candidate key byte that makes the column most English.
    # TODO 4: crib-drag. Guess a word (" the ", " and ", ...) at some offset of one
    #         plaintext, derive the key bytes it implies and check whether the
    #         other plaintexts still read as English. Fix key bytes by hand.

    for c in cts:
        print(xor(c, key).decode("latin-1"))
    # When a sentence contains SC{...}:  print(o.cmd("submit SC{...}"))


# %% ---------------------------------------------------------------- Task B


def task_b() -> None:
    o = Oracle.from_env(5102)
    print("\n".join(o.welcome))                      # your variant
    tokens = [int(t) for t in o.cmd("session 200")]   # 200 sessions of your own account
    print(tokens[:5], "...")

    # TODO 5: the generator satisfies r[i] = r[i-a] + r[i-b] mod 2^32 and outputs
    #         r[i] >> 1, for lags a > b that you do not know (handout, Task B).
    #         Write fits(a, b): does tokens[n] == tokens[n-a] + tokens[n-b]
    #         (mod 2^31), allowing off-by-one, hold for every n you have?
    # TODO 6: search the pairs (a, b) until one fits. Why off by one?
    # TODO 7: predict the next output and log in as admin:
    #         print(o.cmd(f"admin {guess}"))   # you get two attempts


# %% Run all tasks (same as: python3 L1/l1.py)
if __name__ == "__main__":
    task_a()
    task_b()
