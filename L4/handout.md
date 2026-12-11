# L4 — CBC done wrong

**Theory:** chapters 14–15 (IND-CPA, IND-CPA modes: CBC, CTR). **Skeleton:**
`L4/l4.py`. **Oracles:** ports 5401 and 5402.

CBC with a random IV is IND-CPA secure. It is still malleable (no integrity),
and with a *predictable* IV it is not even IND-CPA. Today you exploit both.

| Part | Task | Target |
|---|---|---|
| **In class** | A — CBC bit flipping | flag before you leave |
| **Before the oral** | B — Predictable IVs | flag + notes |

Your group's variant (record format and target field in A, secret format in
B) is shown when you log in, and with `info`. See L0 for the set-up.

Notation: ⊕ is XOR, ‖ concatenation, E/D the block cipher (AES, 16-byte blocks).
CBC encrypts blocks P₁ P₂ … as C₀ = IV, **Cⱼ = E(Pⱼ ⊕ Cⱼ₋₁)**, and decrypts as
**Pⱼ = D(Cⱼ) ⊕ Cⱼ₋₁**.

<!-- example:start -->
## What the oracles look like

Real sessions with a **demo group** (G00), so that you can write your parsing
code before the class. Your group's keys, flags and variant are different:
check your own welcome lines when you connect. Long hex lines are cut here;
the oracle sends them whole. From Python, `o.welcome` holds the lines after
login and `o.cmd("...")` returns the lines of one answer.

```
$ python3 sclient.py 5401
== L4 / CBC records ==
The server stores your input inside a record encrypted with AES-CBC (random IV, no MAC). It removes the field separator and '=' from your input.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
Your record: type=order;user=guest;note=<your input>;shipping=standard
Field separator ';'. Goal: a record containing the field admin=true
> store 68656c6c6f
a59037d496eb78cbbf647627e002fb187e354f1d336cb3d5ea1e03d4… (80 bytes)
> load a59037d496eb78cbbf647627e002fb187e354f1d336cb3d5ea1e03d43a98618fb702ffea81c344f20e29a10cbfa5aa88e91090fb…
Record accepted (4 fields), admin is 'not set'.
```

```
$ python3 sclient.py 5402
== L4 / predictable IV ==
A vault encrypts with AES-CBC. It picks its IVs in a predictable way. Encrypt anything you like, and open the vault with its 3-digit code.
Start with: login <group> <token>
(logged in as G00; type help, or quit to leave)
The secret message is 'door code: ddd' (ddd = 3 secret digits), PKCS#7-padded to one block.
Watch the IVs: find the rule the server uses to choose the next one.
> secret
f394af85ac5bf3031901ac58d80059165d5c5537b96106bc26663b9087762843
> encrypt 00
5d5c5537b96106bc26663b908776284351f54b52d0adbc4fb47b26986594ea33
> open 123
Wrong. 2 attempt(s) left.
```
<!-- example:end -->

## Task A — CBC bit flipping (port 5401) · in class

A server keeps a record with your input inside it, encrypted with AES-CBC
(random IV, **no MAC**):

    <prefix><your input><suffix>        e.g.  type=order;user=guest;note=<input>;shipping=standard

When you log in, the oracle shows your record format, its field separator and
your goal: a field such as `admin=true`. The server **removes the separator and
`=`** from your input, so you cannot just type `;admin=true`.

- `store <hex>`: your input is the hex-decoded bytes (at most 256). The server
  removes the separator and `=` from them, puts what is left in place of
  `<your input>` in your record format, PKCS#7-pads the **whole record**
  (prefix + input + suffix) and encrypts it with a fresh random IV. It returns
  hex(IV ‖ C). You send only your input: the server adds the prefix and suffix.
- `load <hex>`: send any hex(IV ‖ C), for example a modified one. The server
  decrypts it, splits it at the separator and reads the `field=value` parts
  (parts without `=`, such as garbage, are ignored). It **never shows you the
  decrypted record**. It answers only with one of:
  - `Record rejected: bad padding.`
  - `Record accepted (N fields), admin is 'not set'.`, the number of fields
    and the value of your goal field;
  - the flag, if your goal field has the goal value.

**The idea.** Look at the decryption rule Pⱼ = D(Cⱼ) ⊕ Cⱼ₋₁. If you XOR a value
δ into the ciphertext block Cⱼ₋₁, then:

- block *j* decrypts to **Pⱼ ⊕ δ**: exactly the change you wanted, at the same
  positions;
- block *j − 1* decrypts to garbage (D of a different block), which you will
  sacrifice.

Steps:

1. Count the bytes of the prefix. Add filler to your input so that it reaches
   the end of a block: then your next bytes start at the beginning of a block.
2. Add one more whole block of filler: this is the block you will sacrifice.
3. Then add your goal with the forbidden characters replaced by allowed ones,
   e.g. `;admin=true` → `XadminXtrue`, with `X` in place of `;` and `=`.
4. `store` it, find the ciphertext block **just before** your goal's block, and
   XOR into it, at the right positions, `X ⊕ ;` and `X ⊕ =`. (Remember the
   answer starts with the IV, which is "C₀".)
5. `load` the modified record and submit the flag.

## Task B — Predictable IVs (port 5402) · before the oral

A vault has encrypted a short secret message with AES-CBC. The message contains
a **3-digit code** (its format is shown when you log in, e.g.
`door code: ddd`) and fits in one block after PKCS#7 padding. `secret` returns
hex(IVₛ ‖ Cₛ). `encrypt <hex>` encrypts anything you like, and `open <ddd>` tries
a code (3 attempts; then the vault picks a new code and you start again).

The vault's IVs are **not random**: each one follows from the previous
encryption by a simple rule.

1. Call `encrypt` a few times and look at the IVs. Find the rule: is the next IV
   the last ciphertext block of the previous answer ("chained", as in TLS 1.0),
   or the previous IV + 1 ("counter")?
2. **Test a guess.** The first block of the secret is Cₛ = E(IVₛ ⊕ m), where m is
   the padded message with the real code. If you know the next IV, IVₙ, encrypt
   the block

       p = IVₙ ⊕ IVₛ ⊕ m_g          (m_g: the padded message with your guess g)

   Its first ciphertext block is E(IVₙ ⊕ p) = E(IVₛ ⊕ m_g), which **equals Cₛ
   exactly when g is the code**. (Your 16-byte p gets a whole block of padding
   added; only the first ciphertext block matters.)
3. Try the guesses until one matches, then `open` the vault and submit the flag.
4. How many queries did you need on average? With the counter rule you know all
   future IVs in advance, so you can send them in one batch (`o.cmds`); with the
   chained rule you cannot. Why?

## For your notes (L4.md) and the oral

Your notes must say **what was specific to your variant**: your record format,
which block you flipped and why; your IV rule and your secret's format.

- Task A: CBC is IND-CPA secure (chapter 15). Why does that not prevent the
  attack, and what would (chapter 18–21)?
- Task B: write the IND-CPA game that CBC with predictable IVs loses, and the
  adversary's advantage. Why is a random IV enough, and what goes wrong with a
  counter even though it never repeats?
