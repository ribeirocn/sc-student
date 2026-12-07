# L0 — Setup week (not graded)

**Skeleton:** `L0/l0.py`. **Oracles:** ports 5001 and 5002.
**Before the class:** README.md, "Setup" (download the lab environment at home).

Nothing today counts for the grade. The goal is that, by the end of the class,
every group can reach the lab oracles, has registered its members, and has
submitted a flag once, so that next week you spend the class on cryptography
and not on installing software.

## 1. Form your group and get your token

Groups have **3 students**. Each group gets a **group id** (e.g. `G03`) and a
**token** (8 hex characters) from us. Keep the token inside your group: anyone
with it can submit flags in your name.

## 2. Set up (ideally done at home before this class)

Follow **README.md, "Setup"**: it takes a few minutes if you start from home.

1. Get the lab files: `docker run … sc-init` in an empty folder (the exact
   command for your system is in README.md and on the course page).
2. Copy `sc.env.example` to `sc.env` and fill in `SC_HOST` (given in class),
   your `SC_GROUP` and `SC_TOKEN`.
3. Start the lab environment: `./sc.sh` (macOS/Linux) or `.\sc.ps1` (Windows),
   or *Reopen in Container* in VS Code. Without Docker, use your own Python as
   described in the README.
4. Inside it, run `sc-check` (without Docker: `python3 env/check.py`). Every line
   should say `[ok]`, including **lab server**.

If something fails, call us now: this is exactly what today is for. **Every
member of the group** should get `sc-check` to pass on their own laptop, so that
we know all laptops work.

## 3. Connect

```
python3 sclient.py 5001
```

You should see a welcome message with **your first flag**.

## 4. Submit the flag and register your group

Still connected to port 5001:

```
submit SC{...}                              (the flag from the welcome message)
members 1102345 1102346 1102347             (your three student numbers)
whoami                                      (check what was registered)
quit
```

If a member changes, run `members` again: the last registration counts.

## 5. Warm-up: XOR with one byte (port 5002)

Next week's lab works with bytes, hex and XOR. Warm up with `L0/l0.py`:
`challenge` returns, in hex, a message XORed with **one secret byte**. Try all
possible bytes, find the one that gives readable text, and submit the flag
hidden in the message.

## Before you leave

- Every member has run `sc-check` with all lines `[ok]` on their own laptop.
- `whoami` shows your three student numbers.
- You submitted both flags (5001 and 5002).
- You read `README.md`: how labs work, variants, flags, the zip and the orals.
