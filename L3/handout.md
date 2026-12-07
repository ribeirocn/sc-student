# L3 — Why ECB fails

**Theory:** chapters 08–13 (block ciphers, AES, block cipher security, cipher
modes). **Skeleton:** `L3/l3.py`, `L3/penguin.py`. **Oracles:** ports 5301–5303.

A good block cipher used block by block, with no randomness and no chaining
(ECB), is not a good encryption scheme. Today you see it, then you exploit it.

| Part | Task | Target |
|---|---|---|
| **In class** | Warm-up, D — ECB or not?, C — Byte-at-a-time decryption | flags D and C before you leave |
| **Before the oral** | finish C if needed; notes | flags + notes |
| Optional | X — Cut and paste | flag |

Your group's variant (the other mode in D, the profile format in X) is shown
when you log in, and with `info`. The block cipher behind C and X is not
announced: finding out what you can about it is part of the task. See L1 for
the connection set-up.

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

`enc <hex>` returns `E_k(your_input || SECRET)` in ECB mode with PKCS#7 padding,
for some block cipher E; the key and `SECRET` never change. Recover `SECRET` (it
contains the flag).

1. Find the block size: send 1, 2, 3, … bytes and watch the ciphertext length.
   As a bonus, deduce the length of `SECRET`. Which block ciphers have this block
   size?
2. Confirm that the mode is ECB.
3. Send `bs − 1` filler bytes: the first block is now `filler || SECRET[0]`.
   Encrypt `filler || g` for all 256 values of `g` and find the match.
4. Generalise: recover the next byte with one byte less of filler, using the
   bytes you already know, and continue across block boundaries.
5. How many queries did you need for the whole secret? Submit the flag.

> Each query is a network round trip. One at a time, thousands of queries can
> take minutes; send the 256 guesses for a byte as **one batch** with
> `o.cmds([...])` (see `README.md`) and the whole secret takes seconds.

## Optional X — Cut and paste (port 5303)

`profile <hex email>` returns your encrypted profile, in the format shown at
login (ECB mode, PKCS#7 padding, the same block cipher as task C; `&` and `=`
are not allowed in the email). `signin <hex>` decrypts a profile and signs you
in. Become `role=admin` by assembling ciphertext blocks from different
profiles. (The email is given in hex, so you can put any byte in it, including
padding bytes.)

## For your notes (L3.md) and the oral

Your notes must say **what was specific to your variant**: the other mode in D,
your block size and what it tells you about the cipher, and (if you did X)
how your profile format determined which blocks you cut.

- Write the IND game that ECB loses (chapter 13, "ECB is not semantic secure")
  and the adversary's advantage.
- Which property of CBC with a random IV (or CTR) defeats Task C, and why does
  it also defeat Task D?
- Task X: name a second weakness, besides determinism, that made it possible.
