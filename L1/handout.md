# L1 — Stream ciphers done wrong

**Theory:** chapters 03 (Symmetric Encryption) and 04 (Stream Ciphers).
**Skeleton:** `L1/l1.py`. **Oracles:** ports 5101 and 5102.

A stream cipher is only as good as two promises: the keystream is never reused,
and nobody can predict it. Today you break both.

| Part | Task | Target |
|---|---|---|
| **In class** | A — Two-time pad | flag before you leave |
| **Before the oral** | B — Predictable session tokens | flag + notes |

Every group has its own **variant** of each task (different texts, a different
generator, …). Your variant is shown when you log in, and with `info`.

## Getting started

Start the lab environment as in L0 (`./sc.sh`, `.\sc.ps1` or VS Code), check
that `sc-check` passes, then script the attack: `python3 L1/l1.py`. If `SC_HOST`
changed, update it in `sc.env`. If you could not connect in L0, tell us at the
start of the class.

<!-- example:start -->
## What the oracles look like

Real sessions with a **demo group** (G00), so that you can write your parsing
code before the class. Your group's keys, flags and variant are different:
check your own welcome lines when you connect. Long hex lines are cut here;
the oracle sends them whole. From Python, `o.welcome` holds the lines after
login and `o.cmd("...")` returns the lines of one answer.

```
$ python3 sclient.py 5101
== L1 / two-time pad ==
A careless server encrypted 15 sentences with the same keystream.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
> ciphertexts
e460a844fd079b7f8f7e24be64374f6c3a10f1ed2725af4add50d443… (100 bytes)
e460a844f90a937bc77837ee763954677917edeb2538fb06c64bc543… (101 bytes)
e460a844e600866ac33d37ab733356767319f0f6333efb05d95ddf06… (114 bytes)
f57ea816f74f9c6ad83d2ca06433546c3a04fbea332fbf4add50d443… (99 bytes)
… (11 more lines)
```

```
$ python3 sclient.py 5102
== L1 / session tokens ==
A web server gives every new session a token from glibc random(). Its generator is seeded when you connect and shared by all sessions.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
Your server calls initstate() with its own state size before using random(),
so the generator is one of glibc's additive generators: find its recurrence.
> session 5
1800978898
968099744
1643926362
644610343
… (1 more line)
> admin 123456789
Wrong. One more attempt for this admin session.
```
<!-- example:end -->

## Task A — Two-time pad (port 5101) · in class

A careless server encrypted 15 English sentences with a stream cipher, using the
**same key and the same nonce** every time, so every sentence was XORed with the
same keystream. `ciphertexts` returns them, one per line, in hex. One of the
sentences contains your flag.

1. XOR two ciphertexts. What is left, and why did the key disappear?
2. **The space trick.** Byte *j* of every ciphertext was encrypted with the same
   key byte *k_j*, so cᵢ[j] ⊕ cₖ[j] = mᵢ[j] ⊕ mₖ[j]. Look at bit 6 (0x40): it is
   set in every letter and clear in the space (0x20). Hence

   | mᵢ[j] ⊕ mₖ[j] | example | result |
   |---|---|---|
   | letter ⊕ letter | `'t' ⊕ 'h'` = 0x74 ⊕ 0x68 | 0x1C, a control character |
   | space ⊕ letter | `' ' ⊕ 't'` = 0x20 ⊕ 0x74 | 0x54 = `'T'`, a letter |

   If cᵢ[j] ⊕ cₖ[j] is a letter for most of the other 14 sentences *k*, then mᵢ[j]
   is probably a space, and the key byte follows exactly: k_j = cᵢ[j] ⊕ 0x20.
   About one character in six of English text is a space, so most columns have
   one in some sentence.
3. **It is a vote, not a rule.** Punctuation and digits (0x21–0x3F) also have bit 6
   clear, so a comma looks exactly like a space to this test, and the key byte
   comes out wrong by `',' ⊕ ' '` = 0x0C (still letters, but the wrong ones).
   In each column, keep the candidate *k_j* under which the most bytes of the
   column decrypt to plausible English (spaces and lowercase letters count most).
4. Your first decryption will be almost right, with some wrong letters and case
   errors. **Crib-drag** to fix them: guess a word in one sentence, compute the
   key bytes it implies, and check that the other 14 sentences still make sense.
5. Find the flag and `submit` it.

> Flags always look like `SC{` + 16 hex digits + `}`. Hex digits have bit 6
> clear too, so the columns under the flag are where the space trick misleads
> you most: use the known format when you fix those key bytes.

## Task B — Predictable session tokens (port 5102) · before the oral

A web server gives every new session a **session token** (a number) produced by
glibc's `random()`. Whoever presents a session's token is treated as the owner of
that session. Your goal is to hijack the administrator's session.

- `session [n]` opens *n* new sessions with **your own ordinary account** and
  shows you the token the server gave each one, in the order they were issued.
  These are the generator's outputs: you can collect as many as you like (up to
  200 per command).
- `admin <guess>` makes the administrator log in: the server issues the **next**
  token to the admin's session, and you present your guess of it. If it matches,
  you are in. You get **two attempts** per admin login; after that the admin logs
  out and the next `admin` uses a new token.

The generator is seeded when you connect and shared by all sessions of that
connection. If you reconnect, it starts from a new seed, so collect your tokens
and hijack the admin within the same connection.

glibc's `random()` (chapter 04, "Predictability attacks") is an *additive
lagged Fibonacci generator*: it keeps a table of 32-bit words and computes

    r[i] = r[i-a] + r[i-b]  (mod 2^32),     output o[i] = r[i] >> 1

for two fixed lags a > b. With the default state the lags are a = 31, b = 3,
but `initstate()` lets a program choose a different state size, and then the
lags change. **Your server chose its own state size**: you do not know a and b.

1. Collect a few hundred tokens with `session`. Show that o[n] = o[n−a] + o[n−b] (mod 2^31)
   holds for most n when you have the right (a, b), and is off by one for the
   others. Why off by one?
2. Find your lags *a* and *b* from the tokens alone. How many candidate pairs did
   you have to test, and how many tokens did you need to be sure?
3. Predict the admin token and take over the session. Submit the flag.
4. **Fix:** what should the server use instead? Show the one-line change in
   Python.

## For your notes (L1.md) and the oral

Your notes must say **what was specific to your variant** (Task B: your lags,
and how you found them), not only what the attack does in general.

- Perfect secrecy holds for the one-time pad. Which assumption of Shannon's
  theorem did the server break in Task A?
- Explain, with the definition from the lectures, why a generator whose next
  output can be predicted is not a secure PRG.
