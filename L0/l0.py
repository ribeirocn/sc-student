"""L0 — Setup week. Skeleton: fill in the TODOs.

    python3 L0/l0.py          # settings in sc.env (see README.md)
"""

# %% Setup (run this cell first): imports and helpers
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sclient import Oracle  # noqa: E402

# %% ---------------------------------------------------------------- Python warm-up
# Run these lines in an interactive Python and make sure you understand each one.
#
#   b = "Hi!".encode()          # str -> bytes
#   list(b)                     # [72, 105, 33]: bytes are integers 0..255
#   b.hex()                     # '486921'
#   bytes.fromhex("486921")     # b'Hi!'
#   bytes(x ^ 0x20 for x in b)  # XOR every byte with 0x20: b'hI\x01'
#   chr(72), ord("H")           # 'H', 72


def task_w() -> None:
    o = Oracle.from_env(5002)
    c = bytes.fromhex(o.one("challenge"))
    print(f"{len(c)} bytes: {c[:16].hex()}...")
    # TODO: the message was XORed with ONE secret byte k (1..255).
    #       Try every k, keep the decryption that is readable text, find the flag
    #       inside it, and submit it:  print(o.cmd("submit SC{...}"))


# %% Run all tasks (same as: python3 L0/l0.py)
if __name__ == "__main__":
    task_w()
