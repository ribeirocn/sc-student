# L2 — Malleability and LFSRs

**Theory:** chapters 04 (malleability) and 05 (LFSR), with 06–07 for the
discussion. **Skeleton:** `L2/l2.py`. **Oracles:** ports 5201, 5202, 5203.

Encryption hides the message, but it does not stop anyone from changing it.
And a keystream generator that is linear is predictable from a few bits.

| Part | Task | Target |
|---|---|---|
| **In class** | A1 — The malleable cookie, A2 — WEP: CRC is not a MAC | both flags before you leave |
| **Before the oral** | B — Breaking an LFSR | flag + notes |

A1 and A2 are the same idea twice; do them in that order. Your group's variant
(cookie format, frame format and addresses, LFSR header) is shown when you log
in, and with `info`. See L0 for the connection set-up.

Notation: ⊕ is XOR, ‖ is concatenation, and for a stream cipher
"encrypt m" means **c = m ⊕ keystream**.

## Task A1 — The malleable cookie (port 5201) · in class

Your bank keeps your session in a cookie encrypted with **AES in CTR mode, with
no MAC**. You do **not** know the key, so you cannot encrypt anything yourself.
What you can do is change a cookie the bank gave you.

When you log in, the oracle shows your cookie's plaintext *m* (the format is
public; e.g. `user=guest;admin=0;amt=0010;exp=2099`) and your goal: a privilege
field to change and an amount to raise to ≥ 9000.

- `cookie` returns `hex(nonce ‖ c)`: an 8-byte nonce, then the ciphertext
  c = m ⊕ KS, where KS is the AES-CTR keystream for that key and nonce. c has
  exactly the length of *m*.
- `redeem <hex>` sends a cookie back: the bank decrypts it with its key and the
  nonce you send, and acts on what it reads.

Use `redeem <hex>` to send a new cookie with different values (i.e. change the user to admin)

## Task A2 — WEP: CRC is not a MAC (port 5202) · in class

A WEP-style frame is

    frame = IV ‖ C,        C = (P ‖ ICV) ⊕ RC4keystream(IV ‖ k)

where IV is 3 bytes sent in clear, *k* is the secret network key, *P* is the
payload and **ICV = CRC-32(P)**, 4 bytes, little-endian. The access point decrypts
the frame, recomputes CRC-32(P), drops the frame if it does not equal the ICV, and
otherwise forwards it to the destination address written in *P*.

When you log in, the oracle shows your payload format, e.g.
`src=10.20.3.45;dst=10.20.3.67;msg=<unknown text>` (the addresses are known, the
message text at the end is not), and the target address you must redirect a
frame to. `frame` captures a frame (hex); `inject <hex>` sends one to the access
point.

Steps:

1. Capture a frame and split it: IV = first 3 bytes, C = the rest. The payload
   length is |C| − 4.
2. Build a difference Δ with the length of *P*: all zeros, except at the position
   of the destination address in your format, where Δ = dst ⊕ target. Then
   P ⊕ Δ is the payload with your target as destination. As in A1, XOR-ing Δ into
   the first |P| bytes of C changes the payload without the key.
3. The ICV no longer matches. Check experimentally, with `zlib.crc32` on random
   byte strings *a* and *b* of equal length, that

       CRC32(a ⊕ b) = CRC32(a) ⊕ CRC32(b) ⊕ CRC32(0…0)

   (CRC is affine over GF(2); the zeros term comes from its fixed initial and
   final values). With a = P and b = Δ:

       CRC32(P ⊕ Δ) = CRC32(P) ⊕ [ CRC32(Δ) ⊕ CRC32(0…0) ]

   The term in brackets depends **only on Δ**: you can compute it without
   knowing P.
4. XOR that 4-byte correction (little-endian) into the last 4 bytes of C, the
   encrypted ICV. `inject` IV ‖ C' and submit the flag.

## Task B — Breaking an LFSR (port 5203) · before the oral

`ciphertext` returns a message encrypted as c = m ⊕ keystream, where the
keystream is the output of **one** secret LFSR (Fibonacci form, as in the slides:
one bit per clock, 8 bits per byte). You do not know its length, taps or seed,
nor the **bit order** inside each byte (most or least significant bit first).
Every message of yours starts with the header shown when you log in.

**You do not guess taps.** For a register of about 80 bits there are far too many
tap sets to try. The Berlekamp–Massey algorithm (BM) takes a sequence of bits
and returns, in one run, the shortest LFSR that generates it: its length *L*
and its connection polynomial C(x) = 1 + c₁x + … + c_L x^L, i.e. the taps:

    s[i] = c₁·s[i−1] ⊕ c₂·s[i−2] ⊕ … ⊕ c_L·s[i−L]    for every i ≥ L

If the sequence really comes from an LFSR of length *L*, **2L known bits** are
enough for BM to find it.

```
BM(s[0..N-1]):
    C = 1, B = 1, L = 0, m = 1               # C, B are polynomials over GF(2)
    for i = 0 .. N-1:
        d = s[i] ⊕ c1·s[i-1] ⊕ … ⊕ cL·s[i-L]      # discrepancy
        if d == 0:          m = m + 1
        else if 2L <= i:    T = C;  C = C + x^m·B;  L = i + 1 - L;  B = T;  m = 1
        else:               C = C + x^m·B;  m = m + 1
    return L, C
```

(Adding polynomials is XOR of their coefficients; `x^m·B` shifts B's
coefficients by *m* positions. Store a polynomial as a list of bits.)

Steps:

1. Known keystream: the first |header| bytes of the ciphertext ⊕ the header.
   Turn them into bits, most significant bit first. How many bits do you have?
2. Run BM **once** on those bits. If 2L is well below the number of bits, you
   found the register. If L comes out about half the number of bits, the
   sequence is not an LFSR sequence: your bit order is wrong. Turn the bytes
   into bits least significant bit first and run BM once more.
3. Regenerate the keystream: start from the first *L* known bits and extend
   with the recurrence above until you have 8 × |ciphertext| bits.
4. Pack the bits into bytes **in the same bit order**, XOR with the ciphertext,
   read the message and submit the flag.

## For your notes (L2.md) and the oral

Your notes must say **what was specific to your variant**: your cookie format and
the bytes you changed, your frame format and the offset of the address, your
LFSR's length and bit order.

- CTR mode with AES is semantically secure (chapter 07). Why does Task A1 not
  contradict that?
- What property do you need instead, and which primitive gives it (chapter 18)?
- Why is a single LFSR useless as a stream cipher, even with a state of almost
  100 bits?
