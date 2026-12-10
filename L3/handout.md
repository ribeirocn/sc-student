# L3 — Why ECB fails

**Theory:** chapters 08–13 (block ciphers, AES, block cipher security, cipher
modes). **Skeleton:** `L3/l3.py`, `L3/penguin.py`. **Oracles:** ports 5301 and 5302.

A good block cipher used block by block, with no randomness and no chaining
(ECB), is not a good encryption scheme. Today you see it, then you exploit it.

| Part | Task | Target |
|---|---|---|
| **In class** | Warm-up, D — ECB or not?, C — Byte-at-a-time decryption | flags D and C before you leave |
| **Before the oral** | finish C if needed; notes | flags + notes |

Your group's variant (the other mode in D) is shown when you log in, and with `info`. The block cipher behind C is not
announced: finding out what you can about it is part of the task. See L0 for
the connection set-up.

<!-- example:start -->
## What the oracles look like

Real sessions with a **demo group** (G00), so that you can write your parsing
code before the class. Your group's keys, flags and variant are different:
check your own welcome lines when you connect. Long hex lines are cut here;
the oracle sends them whole. From Python, `o.welcome` holds the lines after
login and `o.cmd("...")` returns the lines of one answer.

```
$ python3 sclient.py 5301
== L3 / mode detection ==
Each round the server encrypts your plaintext with AES, adding 5-10 random bytes before and after it. Win 20 rounds in a row.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
Your server uses either ECB or CBC (random IV/nonce), chosen at random each round. Answer with: guess ecb | guess cbc
> encrypt 4141414141414141414141414141414141414141414141414141414141414141
bd7a4396e6388a9f954f52aa675e9c362bb4f86c586a352dcf3aee0c… (48 bytes)
> guess ecb
Correct. Streak 1/20.
```

```
$ python3 sclient.py 5302
== L3 / ECB suffix oracle ==
The server returns E_k(your_input || SECRET) in ECB mode with PKCS#7 padding, for some block cipher E. The key k and SECRET never change.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
> enc
94b7dabad6ba8abc9c72d5b44cb7ef5ce705b095dc61ebdea5767824… (112 bytes)
> enc 41
c579f61200511a3ea3d4962669c097482bdca7a1f1816c63bc6eb3fe… (112 bytes)
> enc 4141414141414141
87071bc1b17db39b3f203377bb8f728e6c33fe26ff24ab73b88b55fa… (112 bytes)
```
<!-- example:end -->

## Warm-up — The ECB penguin (10 minutes, local) · in class

If you have not installed it in L0, `python3 -m pip install pillow`; then run `python3 penguin.py logo.png` on any PNG or JPEG
with large areas of one colour (a logo or an icon works best; photos show much
less). It encrypts the raw pixels with AES in ECB and in CTR mode and writes
`logo_ecb.png` and `logo_ctr.png`. Compare them: what does the ECB image reveal,
and why?

## Task D — ECB or not? (port 5301) · in class

Each round, `encrypt <hex>` encrypts **your** plaintext under a fresh random key,
with ECB or with your variant's other mode (shown at login), chosen at random,
after adding 5 to 10 random bytes before and after it. Then `guess` the mode.
Win 20 rounds in a row to get the flag.

1. Choose the plaintext so that ECB always gives itself away.
2. This is an **indistinguishability game** (chapter 12). Who is the challenger,
   who is the adversary, and what is your advantage?

## Task C — Byte-at-a-time ECB decryption (port 5302) · in class

`enc <hex>` returns `E_k(your_input ‖ SECRET)` in ECB mode with PKCS#7 padding,
for some block cipher E; the key and `SECRET` never change. Recover `SECRET` (it
contains the flag).

**The one fact the attack uses:** in ECB, two equal plaintext blocks always give
two equal ciphertext blocks. So if you can make the server encrypt a block in
which **only one byte is unknown**, you can find that byte by encrypting the
same block yourself with each of the 256 possible values and seeing which
ciphertext block matches.

**Step 1 — block size and mode.** Send 0, 1, 2, … bytes and watch the length of
the ciphertext: it jumps by one block at some point, and the jump is the block
size *bs*. Then send 3·bs equal bytes: if two ciphertext blocks are equal, it is
ECB. (Bonus: from the input length at which the jump happened, deduce the length
of `SECRET`. Which block ciphers have your block size?)

**Step 2 — the first byte.** In the example below *bs* = 8, `A` is your filler
byte, and S₀ S₁ S₂ … are the unknown bytes of `SECRET`.

Send bs − 1 = 7 filler bytes. What the server encrypts is your input followed by
the secret, so the first block holds 7 known bytes and **one** unknown byte:

    you send   A A A A A A A
    encrypted  [A A A A A A A S₀] [S₁ S₂ S₃ S₄ S₅ S₆ S₇ S₈] [S₉ …

Keep the first ciphertext block: this is the *target*. Now send, for every value
g = 0 … 255, the block `A A A A A A A g` and keep the first ciphertext block of
each answer. Exactly one of them equals the target: that g is S₀.

**Step 3 — the next bytes of the first block.** Send one filler byte less, so the
secret moves one position to the left:

    you send   A A A A A A
    encrypted  [A A A A A A S₀ S₁] [S₂ …

S₀ is known now, so again only the last byte is unknown: try all
`A A A A A A S₀ g` and match. Continue: with 5 filler bytes the first block is
`A A A A A S₀ S₁ S₂`, and so on, until you know S₀ … S₇.

**Step 4 — past the first block.** For S₈ start again with 7 filler bytes, but
look at the **second** ciphertext block:

    you send   A A A A A A A
    encrypted  [A A A A A A A S₀] [S₁ S₂ S₃ S₄ S₅ S₆ S₇ S₈] [S₉ …

Its first 7 bytes S₁ … S₇ are known and its last byte S₈ is not: build the 256
guesses as `S₁ S₂ S₃ S₄ S₅ S₆ S₇ g`. In general, to find byte *n*:

- send bs − 1 − (n mod bs) filler bytes;
- the target is ciphertext block number ⌊n / bs⌋;
- each guess is: **the last bs − 1 bytes of (filler ‖ known secret bytes)**, then g;
- compare the target with the **first** block of each guess's ciphertext.

Stop when you have as many bytes as the length of `SECRET`, read the flag and
submit it. How many queries did you need for the whole secret?

> Each query is a network round trip. One at a time, thousands of queries can
> take minutes; send the target and the 256 guesses for a byte as **one batch**
> with `o.cmds([...])` (see `README.md`) and the whole secret takes seconds.

## For your notes (L3.md) and the oral

Your notes must say **what was specific to your variant**: the other mode in D,
and your block size and what it tells you about the cipher.

- Write the IND game that ECB loses (chapter 13, "ECB is not semantic secure")
  and the adversary's advantage.
- Which property of CBC with a random IV (or CTR) defeats Task C, and why does
  it also defeat Task D?
